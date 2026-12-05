"""De onde vem a LLM: Amazon Bedrock, ou um simulado para testar sem credenciais."""

from __future__ import annotations

import json
import re

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.config import Configuracao

TEMPO_LIMITE_S = 20  # por tentativa
REPETICOES = 2  # além da primeira; a AWS espera cada vez mais entre elas


def criar_bedrock(cfg: Configuracao):
    from langchain_aws import ChatBedrockConverse

    # sem temperature de propósito: modelos atuais recusam parâmetros de amostragem
    return ChatBedrockConverse(
        model=cfg.bedrock_model_id,
        region_name=cfg.aws_region,
        credentials_profile_name=cfg.aws_profile,
        max_tokens=2000,
        timeout=TEMPO_LIMITE_S,
        max_retries=REPETICOES,
    )


def _responder_simulado(mensagens) -> AIMessage:
    sistema, pessoa = mensagens[0].content, mensagens[-1].content
    if '"tipo"' not in sistema:
        return AIMessage("")  # sem redação: o grafo usa o texto pronto
    achou = re.search(r"(?i)^\s*(?:de\s+)?(.+?)\s+(?:para|pra|até)\s+(.+?)[?.!]*\s*$", pessoa)
    dados = {"tipo": "fora_do_escopo"}
    if achou:
        dados = {"tipo": "trajeto", "origem": achou[1], "destino": achou[2]}
    return AIMessage(json.dumps(dados, ensure_ascii=False))


def criar_simulado():
    """NÃO é IA: só entende "de X para Y". Serve para testar o grafo."""
    return RunnableLambda(_responder_simulado, name="llm-simulada")
