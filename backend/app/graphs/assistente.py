"""O grafo de IA (LangGraph).

    entender (LLM) -> supervisor -> planejar -> tarifar -> validar -> responder (LLM)
                                 -> informar ------------------------> responder
                                 -> (falta dado) ---------------------> responder

Só "entender" e "responder" usam LLM. Todo dado de transporte vem das ferramentas.
"""

from __future__ import annotations

import logging

from langchain_core.language_models import LanguageModelLike
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from app.agents.intencao import analisar
from app.agents.resposta import redigir
from app.evaluation.validador import validar_trajeto
from app.schemas.conversa import Estado, Turno
from app.schemas.trajeto import Tarifa, TrajetoEncontrado
from app.services.grafo import Rede
from app.services.rotas import planejar
from app.services.tarifas import calcular
from app.tools.estacoes import consultar_estacao, estacoes_da_linha, listar_linhas
from app.tools.resolver import resolver

log = logging.getLogger(__name__)


def _ou(opcoes: list[str]) -> str:
    return " ou ".join(opcoes) if len(opcoes) < 3 else f"{', '.join(opcoes[:-1])} ou {opcoes[-1]}"
LIMITE_HISTORICO = 6

SEM_STATUS = (
    "Não tenho informação em tempo real, então não sei dizer se uma linha está funcionando, "
    "parada ou cheia. Consulte os canais oficiais antes de sair. Posso montar o caminho."
)
FORA = "Eu ajudo com trajetos, estações e linhas de metrô e trem de São Paulo. Para onde você vai?"
NAO_ENTENDI = "Tive um problema para interpretar sua mensagem. Pode tentar de novo?"


def montar_grafo(
    llm: LanguageModelLike,
    rede: Rede,
    tarifas: dict,
    memoria: BaseCheckpointSaver | None = None,
):
    def entender(estado: Estado, config: RunnableConfig) -> dict:
        zerado = {
            "intencao": None, "proximo": "responder", "trajeto": None, "informacao": None,
            "problemas": [], "aviso_interno": None, "resposta": "", "situacao": "respondido",
        }
        try:
            zerado["intencao"] = analisar(llm, estado, config)
        except Exception as erro:  # noqa: BLE001 - falha da IA vira resposta, não 500
            log.warning("falha ao interpretar: %s", type(erro).__name__)
            zerado.update(resposta=NAO_ENTENDI, situacao="erro", aviso_interno=type(erro).__name__)
        return zerado

    def supervisor(estado: Estado) -> dict:
        i = estado.intencao
        if i is None:
            return {}
        if i.tipo == "status":
            return {"resposta": SEM_STATUS, "situacao": "nao_sei"}
        if i.tipo == "fora_do_escopo":
            return {"resposta": FORA, "situacao": "precisa_info"}
        if i.tipo in ("estacao", "linha"):
            return {"proximo": "informar"}

        origem, destino = estado.origem, estado.destino
        if i.inverter:
            origem, destino = destino, origem
        origem, destino = i.origem or origem, i.destino or destino
        novo = {"origem": origem, "destino": destino, "perfil": i.perfil or estado.perfil}

        perguntas = []
        for campo, texto, falta in (
            ("origem", origem, "De qual estação você vai sair?"),
            ("destino", destino, "Para qual estação você quer ir?"),
        ):
            if not texto:
                perguntas.append(falta)
                continue
            r = resolver(rede, texto)
            if r.nome:
                novo[campo] = r.nome
                continue
            novo[campo] = None  # não guardamos um nome que não existe
            if r.opcoes:
                perguntas.append(f'Sobre "{texto}", você quis dizer {_ou(r.opcoes)}?')
            else:
                perguntas.append(
                    f'Não encontrei "{texto}" entre as estações de metrô e trem. '
                    "Ainda não busco endereços nem pontos de ônibus. Qual estação fica perto?"
                )
        if perguntas:
            return {**novo, "resposta": "\n".join(perguntas), "situacao": "precisa_info"}
        return {**novo, "proximo": "planejar"}

    def planejador(estado: Estado) -> dict:
        t = planejar(rede, estado.origem, estado.destino)
        if t is None:
            return {
                "resposta": f"Não achei caminho entre {estado.origem} e {estado.destino} "
                "nos dados que tenho.",
                "situacao": "nao_sei",
            }
        if not t.etapas:
            return {"resposta": f"Você já está em {t.destino}.", "situacao": "respondido"}
        return {"trajeto": TrajetoEncontrado.model_validate(t)}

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

    def informar(estado: Estado) -> dict:
        i = estado.intencao
        if i.tipo == "linha":
            numero = "".join(c for c in (i.linha or "") if c.isdigit()).lstrip("0")
            for linha in listar_linhas(rede):
                if numero and linha["linha"].split()[-1].lstrip("L0") == numero:
                    dados = estacoes_da_linha(rede, linha["linha"])
                    return {
                        "informacao": f"{dados['linha']}, sentido {dados['sentido']}: "
                        + ", ".join(dados["estacoes"])
                        + "."
                    }
            return {
                "resposta": "Não identifiquei essa linha de metrô ou trem. Qual o número dela?",
                "situacao": "precisa_info",
            }
        r = resolver(rede, i.estacao or "")
        if not r.nome:
            texto = i.estacao or ""
            if r.opcoes:
                pergunta = f'Sobre "{texto}", você quis dizer {_ou(r.opcoes)}?'
            elif texto:
                pergunta = (
                    f'Não encontrei "{texto}" entre as estações de metrô e trem. '
                    "Ainda não busco endereços nem pontos de ônibus. Qual é a estação?"
                )
            else:
                pergunta = "Qual é a estação?"
            return {"resposta": pergunta, "situacao": "precisa_info"}
        dados = consultar_estacao(rede, r.nome)
        texto = f"{dados['nome']} é atendida por: {', '.join(dados['linhas'])}."
        for lig in dados["ligacoes"]:
            texto += f" Tem ligação a pé com {lig['estacao']} (cerca de {lig['minutos']:.0f} min)."
        return {"informacao": texto}

    def responder(estado: Estado, config: RunnableConfig) -> dict:
        extra: dict = {}
        if estado.trajeto:
            texto, motivo = redigir(llm, estado.trajeto, config)
            extra["aviso_interno"] = motivo
        elif estado.informacao:
            texto = f"{estado.informacao}\nFonte: GTFS da SPTrans, com complementos nossos."
        else:
            texto = estado.resposta
        turnos = [Turno(autor="pessoa", texto=estado.mensagem), Turno(autor="assistente", texto=texto)]
        return {**extra, "resposta": texto, "historico": (estado.historico + turnos)[-LIMITE_HISTORICO:]}

    def depois_do_supervisor(estado: Estado) -> str:
        return estado.proximo

    def depois_do_planejador(estado: Estado) -> str:
        return "tarifar" if estado.trajeto else "responder"

    g = StateGraph(Estado)
    g.add_node("entender", entender)
    g.add_node("supervisor", supervisor)
    g.add_node("planejar", planejador)
    g.add_node("tarifar", tarifar)
    g.add_node("validar", validar)
    g.add_node("informar", informar)
    g.add_node("responder", responder)

    g.add_edge(START, "entender")
    g.add_edge("entender", "supervisor")
    g.add_conditional_edges("supervisor", depois_do_supervisor, ["planejar", "informar", "responder"])
    g.add_conditional_edges("planejar", depois_do_planejador, ["tarifar", "responder"])
    g.add_edge("tarifar", "validar")
    g.add_edge("validar", "responder")
    g.add_edge("informar", "responder")
    g.add_edge("responder", END)
    return g.compile(checkpointer=memoria)
