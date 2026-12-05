"""LLM-as-a-Judge: outra chamada de IA avalia o que a primeira escreveu.

`julgar` dá notas a textos de rota, só na avaliação. `julgar_conversa` roda antes do envio, nas
falas livres que afirmam algo (ADR-018).
"""

from __future__ import annotations

import json

from langchain_core.language_models import LanguageModelLike
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel, Field

from app.agents.prompts import JUDGE, JUDGE_CONVERSA, VERSAO_JUDGE, VERSAO_JUDGE_CONVERSA

CRITERIOS = ("clareza", "relevancia", "completude", "fundamentacao", "iniciante")
APROVA_A_PARTIR_DE = 4

# meta da calibração, definida antes da primeira rodada
MAXIMO_DE_ERROS_PERDIDOS = 0
MAXIMO_DE_ALARMES_FALSOS = 1


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise ValueError("a resposta da IA não trouxe JSON")
    return json.loads(texto[ini : fim + 1])


class Veredito(BaseModel):
    motivo: str
    clareza: int = Field(ge=1, le=5)
    relevancia: int = Field(ge=1, le=5)
    completude: int = Field(ge=1, le=5)
    fundamentacao: int = Field(ge=1, le=5)
    iniciante: int = Field(ge=1, le=5)

    def reprovados(self) -> list[str]:
        return [c for c in CRITERIOS if getattr(self, c) < APROVA_A_PARTIR_DE]


def julgar(
    llm: LanguageModelLike,
    pergunta: str,
    dados: dict,
    resposta: str,
    config: RunnableConfig | None = None,
) -> Veredito:
    pedido = json.dumps(
        {"pergunta": pergunta, "dados": dados, "texto_do_assistente": resposta}, ensure_ascii=False
    )
    saida = llm.invoke(
        [SystemMessage(JUDGE), HumanMessage(pedido)], {**(config or {}), "run_name": VERSAO_JUDGE}
    )
    return Veredito.model_validate(extrair_json(str(saida.text)))


def concorda(caso: dict, v: Veredito) -> bool:
    """Caso com erro plantado: o juiz reprova um dos critérios-alvo. Caso bom: não reprova nada."""
    if caso["reprovar_em"]:
        return bool(set(caso["reprovar_em"]) & set(v.reprovados()))
    return not v.reprovados()


class Conferencia(BaseModel):
    motivo: str
    aprovada: bool


def julgar_conversa(
    llm: LanguageModelLike,
    pergunta: str,
    anterior: list[dict],
    fontes: str,
    resposta: str,
    config: RunnableConfig | None = None,
) -> Conferencia:
    pedido = json.dumps(
        {"mensagem": pergunta, "conversa_anterior": anterior, "fontes": fontes,
         "resposta": resposta},
        ensure_ascii=False,
    )
    saida = llm.invoke(
        [SystemMessage(JUDGE_CONVERSA), HumanMessage(pedido)],
        {**(config or {}), "run_name": VERSAO_JUDGE_CONVERSA},
    )
    return Conferencia.model_validate(extrair_json(str(saida.text)))
