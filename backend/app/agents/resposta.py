"""Response Generator (usa LLM): explica o trajeto. Preço, tempo e fontes são escritos por código.

Antes de aceitar o texto da IA, conferimos se ele só cita o que está nos dados. Se não passar,
usamos o texto pronto.
"""

from __future__ import annotations

import re

from langchain_core.language_models import LanguageModelLike
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig

from app.agents.prompts import RESPOSTA, VERSAO_RESPOSTA
from app.schemas.trajeto import TrajetoEncontrado
from app.services.grafo import normalizar

_LINHA = re.compile(r"\b(?:linha\s+|l)0*(\d{1,2})\b")
_VALOR = re.compile(r"r\$\s*\d")
# cores e apelidos de linha: não vão nos dados enviados à IA, então ela estaria completando sozinha
_COR = re.compile(
    r"\b(azul|verde|vermelh[ao]|amarel[ao]|lilas|laranja|rox[ao]|prata|rubi|diamante"
    r"|esmeralda|turquesa|coral|safira|jade)\b"
)


# "desembre" não existe; o modelo escreve isso com frequência no lugar de "desça"
_DESEMBRE = re.compile(r"\b([Dd])esembre\b")


def corrigir_portugues(texto: str) -> str:
    return _DESEMBRE.sub(r"\1esça", texto)


def _paradas(n: int) -> str:
    return "1 parada" if n == 1 else f"{n} paradas"


def explicar_sem_ia(t: TrajetoEncontrado) -> str:
    linhas = []
    for i, e in enumerate(t.etapas, 1):
        linhas.append(
            f"{i}. Em {e.embarque}, pegue a {e.rota} sentido {e.sentido}. "
            f"{'É' if e.paradas == 1 else 'São'} {_paradas(e.paradas)} até {e.desembarque}."
        )
    if t.baldeacoes:
        linhas.append("Baldeações: " + ", ".join(b.estacao for b in t.baldeacoes) + ".")
    return "\n".join(linhas)


def _posicoes(nome: str, texto: str) -> list[int]:
    """Onde o nome aparece como palavra inteira no texto já normalizado."""
    return [m.start() for m in re.finditer(rf"(?<!\w){re.escape(normalizar(nome))}(?!\w)", texto)]


def _conferir_embarques(simples: str, t: TrajetoEncontrado) -> str | None:
    for e in t.etapas:
        subidas, descidas = _posicoes(e.embarque, simples), _posicoes(e.desembarque, simples)
        if not subidas:
            return f"não citou o embarque em {e.embarque}"
        if descidas and subidas[0] > descidas[-1]:
            return f"citou {e.desembarque} antes do embarque em {e.embarque}"
    destino = re.escape(normalizar(t.etapas[-1].desembarque))
    # "embarque na <destino>" ou "embarque e desça em <destino>": ninguém sobe onde a viagem acaba
    if re.search(
        rf"\bembar(?:que|car|ca)(?:\s+e\s+\w+)?\s+(?:em|na|no)\s+(?:estacao\s+)?\W*{destino}(?!\w)",
        simples,
    ):
        return f"mandou embarcar no destino, {t.etapas[-1].desembarque}"
    return None


def conferir_texto(texto: str, t: TrajetoEncontrado) -> str | None:
    """Motivo para rejeitar o texto da IA, ou None. Pega os erros mais graves, não todos."""
    if not texto.strip():
        return "texto vazio"
    simples = normalizar(texto.replace("*", ""))
    faltando = [e.desembarque for e in t.etapas if normalizar(e.desembarque) not in simples]
    if faltando:
        return f"não citou o desembarque em {faltando[0]}"
    validas = {int(re.findall(r"\d+", e.rota)[-1]) for e in t.etapas if re.search(r"\d", e.rota)}
    estranhas = {int(n) for n in _LINHA.findall(simples)} - validas
    if estranhas:
        return f"citou a linha {min(estranhas)}, que não está no trajeto"
    if _VALOR.search(simples):
        return "escreveu um preço"
    nomes = {n for e in t.etapas for n in (e.embarque, e.desembarque, e.sentido, e.rota)}
    sem_nomes = simples
    for nome in sorted((normalizar(n) for n in nomes), key=len, reverse=True):
        sem_nomes = re.sub(rf"(?<!\w){re.escape(nome)}(?!\w)", " ", sem_nomes)
    if cor := _COR.search(sem_nomes):
        return f"citou a cor ou apelido de linha \"{cor[1]}\", que não está nos dados"
    return _conferir_embarques(simples, t)


def rodape(t: TrajetoEncontrado) -> str:
    partes = [f"Tempo estimado: {t.minutos_total:.0f} min."]
    f = t.tarifa
    if f:
        if f.valor_brl is not None:
            partes.append(f"Tarifa ({f.perfil.replace('_', '-')}): R$ {f.valor_brl:.2f}.")
        else:
            partes.append(
                f"Tarifa não confirmada (a partir de R$ {f.valor_minimo_brl:.2f})."
            )
        partes += [f"Atenção: {o}" for o in f.observacoes]
    partes.append(t.aviso)
    partes.append("Não tenho informação em tempo real sobre o funcionamento das linhas.")
    fontes = "GTFS da SPTrans, com complementos nossos"
    if f:
        fontes += f"; tabela de tarifas vigente desde {f.vigente_desde} ({f.fonte_url})"
    partes.append(f"Fontes: {fontes}.")
    return re.sub(r"R\$ (\d+)\.(\d{2})", r"R$ \1,\2", "\n".join(partes))


def redigir(
    llm: LanguageModelLike, t: TrajetoEncontrado, config: RunnableConfig
) -> tuple[str, str | None]:
    """(resposta completa, motivo do texto pronto ou None se o texto é da IA)."""
    dados = t.model_dump_json(include={"origem", "destino", "etapas", "baldeacoes"})
    motivo = None
    try:
        saida = llm.invoke(
            [SystemMessage(RESPOSTA), HumanMessage(dados)], {**config, "run_name": VERSAO_RESPOSTA}
        )
        texto = corrigir_portugues(str(saida.text).strip())
        motivo = conferir_texto(texto, t)
    except Exception as erro:  # noqa: BLE001 - IA fora do ar não pode derrubar um trajeto já calculado
        motivo = f"IA indisponível ({type(erro).__name__})"
    if motivo:
        texto = explicar_sem_ia(t)
    return f"{texto}\n\n{rodape(t)}", motivo
