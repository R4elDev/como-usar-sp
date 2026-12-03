"""Intent Analyzer (usa LLM): transforma a frase em uma Intencao validada."""

from __future__ import annotations

import json

from langchain_core.language_models import LanguageModelLike
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig

from app.agents.prompts import INTENCAO, VERSAO_INTENCAO
from app.schemas.conversa import Estado, Intencao


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise ValueError("a resposta da IA não trouxe JSON")
    return json.loads(texto[ini : fim + 1])


def analisar(llm: LanguageModelLike, estado: Estado, config: RunnableConfig) -> Intencao:
    anterior = next(
        (t.texto for t in reversed(estado.historico) if t.autor == "assistente"), "nenhuma"
    )
    sistema = INTENCAO.format(
        origem=estado.origem, destino=estado.destino, perfil=estado.perfil, anterior=anterior[:400]
    )
    saida = llm.invoke(
        [SystemMessage(sistema), HumanMessage(estado.mensagem)],
        {**config, "run_name": VERSAO_INTENCAO},
    )
    return Intencao.model_validate(extrair_json(str(saida.text)))
