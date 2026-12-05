"""O agente da conversa (usa LLM): fala com a pessoa e decide quando chamar uma ferramenta.

As ferramentas só são declaradas aqui; quem executa é o grafo, em código. O texto livre da IA
passa por uma conferência antes de ser entregue.
"""

from __future__ import annotations

import re

from langchain_core.language_models import LanguageModelLike
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from app.agents.prompts import CONVERSA, VERSAO_CONVERSA
from app.agents.resposta import _COR, _LINHA, corrigir_portugues
from app.schemas.conversa import Estado, Perfil
from app.services.grafo import normalizar


@tool
def planejar_trajeto(
    origem: str | None = None,
    destino: str | None = None,
    perfil: Perfil | None = None,
    inverter: bool = False,
) -> str:
    """Calcula o caminho e a tarifa entre duas estações. Envie só o que a pessoa disse agora;
    o sistema lembra o resto. Use inverter=true quando ela pedir a volta."""
    return ""


@tool
def consultar_estacao(nome: str) -> str:
    """Quais linhas atendem uma estação e que ligações a pé ela tem."""
    return ""


@tool
def estacoes_da_linha(numero: str) -> str:
    """Lista em ordem as estações de uma linha de metrô ou trem."""
    return ""


@tool
def status_das_linhas() -> str:
    """Use quando perguntarem se uma linha está funcionando, parada, lotada ou atrasada."""
    return ""


FERRAMENTAS = [planejar_trajeto, consultar_estacao, estacoes_da_linha, status_das_linhas]

_PRECO = re.compile(r"r\$\s*\d+(?:[.,]\d{2})?")
_MINUTOS = re.compile(r"\b(\d+)\s*min")
_ORIENTACAO = re.compile(r"\b(?:embarque (?:em|na|no)|desca (?:em|na|no)|baldeie)\b")
_STATUS = re.compile(r"\b(?:esta|estao|segue|seguem) (?:funcionando|operando|parad|normal|lotad)")


def _sem_pensamento(texto: str) -> str:
    return re.sub(r"(?s)<thinking>.*?</thinking>", "", texto).strip()


def texto_de(mensagem: AIMessage) -> str:
    return corrigir_portugues(_sem_pensamento(str(mensagem.text)))


def conferir_conversa(texto: str, fontes: str, pergunta: str) -> str | None:
    """Motivo para rejeitar uma fala livre da IA, ou None.

    `fontes` é o que veio das ferramentas (agora ou antes na conversa). Pega as invenções mais
    graves: preço, tempo, linha, cor, instrução de embarque e situação de linha. Não confere
    cada nome de estação citado.
    """
    if not texto:
        return "texto vazio"
    simples = normalizar(texto.replace("*", ""))
    base = normalizar(fontes)
    citado = f"{base} {normalizar(pergunta)}"
    if any(valor not in base for valor in _PRECO.findall(simples)):
        return "escreveu um preço que não veio das ferramentas"
    if any(not re.search(rf"\b{n}\s*min", base) for n in _MINUTOS.findall(simples)):
        return "escreveu um tempo que não veio das ferramentas"
    conhecidas = {int(n) for n in _LINHA.findall(citado)}
    if {int(n) for n in _LINHA.findall(simples)} - conhecidas:
        return "citou uma linha que não veio das ferramentas"
    if any(cor not in citado for cor in _COR.findall(simples)):
        return "citou cor ou apelido de linha"
    if _ORIENTACAO.search(simples) and not base:
        return "deu orientação de caminho sem consultar o trajeto"
    for frase in re.split(r"[.!?\n]", simples):
        if _STATUS.search(frase) and not re.search(r"\b(?:nao|se)\b", frase):
            return "afirmou a situação de uma linha"
    return None


def mensagens_para_ia(estado: Estado) -> list[BaseMessage]:
    sistema = CONVERSA.format(origem=estado.origem, destino=estado.destino, perfil=estado.perfil)
    antes = [
        HumanMessage(t.texto) if t.autor == "pessoa" else AIMessage(t.texto[:700])
        for t in estado.historico
    ]
    return [SystemMessage(sistema), *antes, HumanMessage(estado.mensagem), *estado.passos]


def falar(llm: LanguageModelLike, mensagens: list[BaseMessage], config: RunnableConfig) -> AIMessage:
    com_ferramentas = llm.bind_tools(FERRAMENTAS) if hasattr(llm, "bind_tools") else llm
    return com_ferramentas.invoke(mensagens, {**config, "run_name": VERSAO_CONVERSA})
