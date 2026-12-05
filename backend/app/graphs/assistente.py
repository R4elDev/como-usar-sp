"""O grafo de IA (LangGraph).

    conversar (LLM) <-> ferramentas -> planejar -> tarifar -> validar -> responder (LLM)
    conversar -> responder   (quando é só conversa)

A IA conversa e escolhe a ferramenta. Todo dado de transporte vem das ferramentas, em código.
"""

from __future__ import annotations

import logging

from langchain_core.language_models import LanguageModelLike
from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from app.agents.conversa import (
    conferir_conversa,
    falar,
    mencionadas,
    mensagens_para_ia,
    texto_de,
)
from app.agents.resposta import redigir
from app.evaluation.judge import julgar_conversa
from app.evaluation.validador import validar_trajeto
from app.schemas.conversa import Estado, Turno
from app.schemas.trajeto import Tarifa, TrajetoEncontrado
from app.services.grafo import Rede
from app.services.rotas import planejar
from app.services.tarifas import calcular
from app.tools.estacoes import consultar_estacao, estacoes_da_linha, listar_linhas
from app.tools.lugares import (
    LONGE_DEMAIS_M,
    Buscador,
    MapaIndisponivel,
    estacao_mais_proxima,
    explicar,
)
from app.tools.resolver import resolver

log = logging.getLogger(__name__)

LIMITE_HISTORICO = 10
LIMITE_DE_RODADAS = 3  # quantas vezes a IA pode pedir ferramenta numa mesma mensagem

SEM_STATUS = (
    "Não tenho informação em tempo real, então não sei dizer se uma linha está funcionando, "
    "parada ou cheia. Consulte os canais oficiais antes de sair. Posso montar o caminho."
)
RESERVA = (
    "Essa eu não consigo confirmar com os dados que tenho. Se quiser, me diga em qual estação você "
    "está e para qual quer ir, que eu monto o caminho."
)
NAO_ENTENDI = "Tive um problema para interpretar sua mensagem. Pode tentar de novo?"
OCUPADO = "Chegaram mensagens demais de uma vez. Espere um minutinho e mande de novo."
FONTE = "Fonte: GTFS da SPTrans, com complementos nossos."
PERFIS = ("comum", "vale_transporte", "estudante")


def _ou(opcoes: list[str]) -> str:
    return " ou ".join(opcoes) if len(opcoes) < 3 else f"{', '.join(opcoes[:-1])} ou {opcoes[-1]}"


def montar_grafo(
    llm: LanguageModelLike,
    rede: Rede,
    tarifas: dict,
    memoria: BaseCheckpointSaver | None = None,
    lugares: Buscador | None = None,
):
    def pelo_mapa(texto: str) -> tuple[str | None, str]:
        """(estação mais próxima, o que dizer). Sem estação quando o lugar não serve."""
        pedir = "Qual estação fica perto?"
        try:
            lugar = lugares(texto) if lugares else None
        except MapaIndisponivel:
            return None, f'Não consegui consultar o mapa para achar "{texto}". {pedir}'
        if lugar is None:
            resto = "Ainda não busco endereços nem pontos de ônibus. " if not lugares else ""
            onde = "entre as estações de metrô e trem" + (" nem no mapa" if lugares else "")
            return None, f'Não encontrei "{texto}" {onde}. {resto}{pedir}'
        estacao, distancia = estacao_mais_proxima(rede, lugar)
        if distancia > LONGE_DEMAIS_M:
            return None, f"{explicar(lugar, estacao, distancia)} É longe para ir a pé. {pedir}"
        return estacao, explicar(lugar, estacao, distancia)

    def pedir_rota(args: dict, memo: dict) -> tuple[str, str, bool]:
        """(retorno da ferramenta, situação, pronto para planejar). Atualiza a memória."""
        origem, destino = memo["origem"], memo["destino"]
        notas = {"origem": memo.get("nota_origem"), "destino": memo.get("nota_destino")}
        if args.get("inverter"):
            origem, destino = destino, origem
            notas = {"origem": notas["destino"], "destino": notas["origem"]}
        origem, destino = args.get("origem") or origem, args.get("destino") or destino
        if args.get("perfil") in PERFIS:
            memo["perfil"] = args["perfil"]
        perguntas, achados = [], []
        for campo, texto, falta in (
            ("origem", origem, "De qual estação você vai sair?"),
            ("destino", destino, "Para qual estação você quer ir?"),
        ):
            memo[campo] = None
            nova = args.get(campo)  # a nota do mapa só vale enquanto o lugar for o mesmo
            memo[f"nota_{campo}"] = None if nova else notas[campo]
            if not texto:
                perguntas.append(falta)
                continue
            r = resolver(rede, texto)
            if r.nome:
                memo[campo] = r.nome
            elif r.opcoes:
                perguntas.append(f'Sobre "{texto}", você quis dizer {_ou(r.opcoes)}?')
            else:
                estacao, fala = pelo_mapa(texto)
                if estacao:
                    memo[campo], memo[f"nota_{campo}"] = estacao, fala
                    achados.append(fala)
                else:
                    perguntas.append(fala)
        if perguntas:
            return "\n".join([*achados, *perguntas]), "precisa_info", False
        return "ok", "respondido", True

    def info_estacao(nome: str) -> tuple[str, str]:
        r = resolver(rede, nome)
        if not r.nome:
            if r.opcoes:
                return f'Sobre "{nome}", você quis dizer {_ou(r.opcoes)}?', "precisa_info"
            return (
                (f'Não encontrei "{nome}" entre as estações de metrô e trem. '
                 "Ainda não busco endereços nem pontos de ônibus."),
                "precisa_info",
            )
        dados = consultar_estacao(rede, r.nome)
        texto = f"{dados['nome']} é atendida por: {', '.join(dados['linhas'])}."
        for lig in dados["ligacoes"]:
            texto += f" Tem ligação a pé com {lig['estacao']} (cerca de {lig['minutos']:.0f} min)."
        return texto, "respondido"

    def info_linha(pedido: str) -> tuple[str, str]:
        numero = "".join(c for c in pedido if c.isdigit()).lstrip("0")
        for linha in listar_linhas(rede):
            if numero and linha["linha"].split()[-1].lstrip("L0") == numero:
                dados = estacoes_da_linha(rede, linha["linha"])
                estacoes = ", ".join(dados["estacoes"])
                return f"{dados['linha']}, sentido {dados['sentido']}: {estacoes}.", "respondido"
        return "Não identifiquei essa linha de metrô ou trem. Qual o número dela?", "precisa_info"

    estacoes = tuple(sorted({rede.nomes_oficiais[k] for k in rede.estacoes}))

    def conferir_fala(
        texto: str, estado: Estado, fontes: str, config: RunnableConfig
    ) -> str | None:
        """Motivo para não enviar a fala, ou None. Primeiro as regras, depois o juiz."""
        if estado.passos and texto == str(estado.passos[-1].content):
            return None  # repetiu o retorno da ferramenta: é texto escrito pelo código
        ditas = [t.texto for t in estado.historico if t.autor == "pessoa"]
        ditas += [estado.mensagem, estado.origem or "", estado.destino or ""]
        if motivo := conferir_conversa(texto, fontes, "\n".join(ditas), estacoes):
            return motivo
        anterior = [t.model_dump() for t in estado.historico[-4:]]
        ditas_agora = mencionadas(estado.mensagem, estacoes)
        guardado = (
            f"origem guardada: {estado.origem}; destino guardado: {estado.destino}; "
            f"estações reconhecidas na mensagem: {', '.join(ditas_agora) or 'nenhuma'}"
        )
        try:
            veredito = julgar_conversa(
                llm, estado.mensagem, anterior, f"{fontes}\n{guardado}", texto, config
            )
        except Exception as erro:  # noqa: BLE001 - sem veredito, a fala não sai
            return f"juiz indisponível ({type(erro).__name__})"
        return None if veredito.aprovada else f"o conferente reprovou: {veredito.motivo}"

    def conversar(estado: Estado, config: RunnableConfig) -> dict:
        saida: dict = {}
        if not estado.passos:  # primeira rodada desta mensagem: limpa o que era da anterior
            saida = {
                "trajeto": None, "informacao": None, "problemas": [], "aviso_interno": None,
                "resposta": "", "situacao": "precisa_info",
            }
            estado = estado.model_copy(update=saida)
        retornos = [p.content for p in estado.passos if isinstance(p, ToolMessage)]
        reconhecidas = mencionadas(estado.mensagem, estacoes)
        mensagens = mensagens_para_ia(estado, reconhecidas=reconhecidas)
        fontes = "\n".join(
            [t.texto for t in estado.historico if t.autor == "assistente"] + retornos
        )
        try:
            ia = falar(llm, mensagens, config)
            if ia.tool_calls and len(retornos) < LIMITE_DE_RODADAS:
                return {**saida, "passos": [*estado.passos, ia], "proximo": "ferramentas"}
            texto = texto_de(ia)
            # citou estação e a IA só falou: sem a ferramenta nada é conferido nem guardado
            sem_ferramenta = bool(reconhecidas) and not retornos
            if sem_ferramenta:
                motivo = (
                    f"a pessoa citou {', '.join(reconhecidas)} e nenhuma ferramenta foi chamada"
                )
            else:
                motivo = conferir_fala(texto, estado, fontes, config)
            if motivo:  # uma segunda chance, dizendo à IA o que estava errado
                log.warning("primeira fala recusada: %s", motivo)
                ia = falar(
                    llm,
                    mensagens_para_ia(estado, motivo, reconhecidas),
                    config,
                    obrigar=sem_ferramenta,
                )
                if ia.tool_calls and len(retornos) < LIMITE_DE_RODADAS:
                    return {**saida, "passos": [*estado.passos, ia], "proximo": "ferramentas"}
                texto = texto_de(ia)
                motivo = conferir_fala(texto, estado, fontes, config)
        except Exception as erro:  # noqa: BLE001 - falha da IA vira resposta, não 500
            log.warning("falha na conversa: %s", type(erro).__name__)
            if retornos:  # a ferramenta já respondeu: entrega o retorno dela
                return {**saida, "resposta": retornos[-1], "proximo": "responder",
                        "aviso_interno": type(erro).__name__}
            aviso = OCUPADO if "Throttling" in type(erro).__name__ else NAO_ENTENDI
            return {**saida, "resposta": aviso, "situacao": "erro",
                    "proximo": "responder", "aviso_interno": type(erro).__name__}
        if motivo:
            log.warning("fala da IA recusada: %s", motivo)
            saida["aviso_interno"] = motivo
            texto = retornos[-1] if retornos else RESERVA
        return {**saida, "resposta": texto, "proximo": "responder"}

    def ferramentas(estado: Estado) -> dict:
        memo = {
            campo: getattr(estado, campo)
            for campo in ("origem", "destino", "perfil", "nota_origem", "nota_destino")
        }
        passos = list(estado.passos)
        extra: dict = {"proximo": "conversar"}
        for chamada in passos[-1].tool_calls:
            nome, args = chamada["name"], chamada["args"]
            if nome == "planejar_trajeto":
                texto, extra["situacao"], pronto = pedir_rota(args, memo)
                if pronto:
                    extra["proximo"] = "planejar"
            elif nome == "consultar_estacao":
                texto, extra["situacao"] = info_estacao(str(args.get("nome") or ""))
            elif nome == "estacoes_da_linha":
                texto, extra["situacao"] = info_linha(str(args.get("numero") or ""))
            elif nome == "status_das_linhas":
                texto, extra["situacao"] = SEM_STATUS, "nao_sei"
            else:
                texto = "Ferramenta desconhecida."
            if nome in ("consultar_estacao", "estacoes_da_linha") and extra["situacao"] == "respondido":
                extra["informacao"] = texto
            passos.append(ToolMessage(texto, tool_call_id=chamada["id"], name=nome))
        return {**memo, **extra, "passos": passos}

    def planejador(estado: Estado) -> dict:
        t = planejar(rede, estado.origem, estado.destino)
        if t is None:
            return {
                "resposta": f"Não achei caminho entre {estado.origem} e {estado.destino} "
                "nos dados que tenho.",
                "situacao": "nao_sei",
            }
        if not t.etapas:
            notas = [n for n in (estado.nota_origem, estado.nota_destino) if n]
            fim = f"Você já está em {t.destino}."
            return {"resposta": " ".join([*notas, fim]), "situacao": "respondido"}
        notas = [n for n in (estado.nota_origem, estado.nota_destino) if n]
        trajeto = TrajetoEncontrado.model_validate(t)
        return {"trajeto": trajeto.model_copy(update={"lugares": notas})}

    def tarifar(estado: Estado) -> dict:
        valor = Tarifa.model_validate(calcular(estado.trajeto, tarifas, estado.perfil))
        return {"trajeto": estado.trajeto.model_copy(update={"tarifa": valor})}

    def validar(estado: Estado) -> dict:
        problemas = validar_trajeto(rede, estado.trajeto)
        if not problemas:
            return {}
        # o planejador é determinístico: repetir daria o mesmo erro (ADR-013)
        log.error("trajeto reprovado: %s", problemas)
        return {
            "problemas": problemas,
            "trajeto": None,
            "resposta": "Calculei um caminho, mas ele não passou na conferência com os dados. "
            "Prefiro não passar uma orientação que pode estar errada.",
            "situacao": "nao_sei",
        }

    def responder(estado: Estado, config: RunnableConfig) -> dict:
        extra: dict = {"passos": []}
        texto = estado.resposta
        if estado.trajeto:
            texto, extra["aviso_interno"] = redigir(llm, estado.trajeto, config)
            extra["situacao"] = "respondido"
        elif estado.informacao:
            texto = f"{texto}\n{FONTE}"
        turnos = [Turno(autor="pessoa", texto=estado.mensagem), Turno(autor="assistente", texto=texto)]
        return {**extra, "resposta": texto, "historico": (estado.historico + turnos)[-LIMITE_HISTORICO:]}

    def proximo(estado: Estado) -> str:
        return estado.proximo

    def depois_do_planejador(estado: Estado) -> str:
        return "tarifar" if estado.trajeto else "responder"

    g = StateGraph(Estado)
    g.add_node("conversar", conversar)
    g.add_node("ferramentas", ferramentas)
    g.add_node("planejar", planejador)
    g.add_node("tarifar", tarifar)
    g.add_node("validar", validar)
    g.add_node("responder", responder)

    g.add_edge(START, "conversar")
    g.add_conditional_edges("conversar", proximo, ["ferramentas", "responder"])
    g.add_conditional_edges("ferramentas", proximo, ["conversar", "planejar"])
    g.add_conditional_edges("planejar", depois_do_planejador, ["tarifar", "responder"])
    g.add_edge("tarifar", "validar")
    g.add_edge("validar", "responder")
    g.add_edge("responder", END)
    return g.compile(checkpointer=memoria)
