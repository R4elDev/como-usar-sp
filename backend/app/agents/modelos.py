"""De onde vem a LLM: Amazon Bedrock, ou um simulado para testar sem credenciais."""

from __future__ import annotations

import os
import re

from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.runnables import RunnableLambda

from app.agents.prompts import JUDGE_CONVERSA, RESPOSTA
from app.config import Configuracao
from app.services.credenciais import sessao_por_papel

TEMPO_LIMITE_S = 20  # por tentativa
REPETICOES = 3  # além da primeira; a AWS espera cada vez mais entre elas


def criar_bedrock(cfg: Configuracao):
    from langchain_aws import ChatBedrockConverse

    if cfg.aws_role_arn:  # hospedagem: identidade temporária em vez de perfil local
        from botocore.config import Config

        cliente = sessao_por_papel(cfg.aws_role_arn, cfg.aws_region).client(
            "bedrock-runtime",
            region_name=cfg.aws_region,
            config=Config(
                read_timeout=TEMPO_LIMITE_S,
                connect_timeout=TEMPO_LIMITE_S,
                retries={"max_attempts": REPETICOES, "mode": "standard"},
            ),
        )
        acesso = {"client": cliente}
    elif cfg.bedrock_api_key:  # chave de API do Bedrock: vale só para o Bedrock
        os.environ["AWS_BEARER_TOKEN_BEDROCK"] = cfg.bedrock_api_key.get_secret_value()
        acesso = {"timeout": TEMPO_LIMITE_S, "max_retries": REPETICOES}
    elif cfg.bedrock_access_key_id and cfg.bedrock_secret_access_key:
        acesso = {
            "aws_access_key_id": cfg.bedrock_access_key_id,
            "aws_secret_access_key": cfg.bedrock_secret_access_key,
            "timeout": TEMPO_LIMITE_S,
            "max_retries": REPETICOES,
        }
    else:
        acesso = {
            "credentials_profile_name": cfg.aws_profile,
            "timeout": TEMPO_LIMITE_S,
            "max_retries": REPETICOES,
        }
    # sem temperature de propósito: modelos atuais recusam parâmetros de amostragem
    return ChatBedrockConverse(
        model=cfg.bedrock_model_id, region_name=cfg.aws_region, max_tokens=2000, **acesso
    )


def chamada_para(intencao: dict) -> AIMessage:
    """O que um agente perfeito faria com um pedido já entendido: serve a testes e avaliação."""
    tipo = intencao["tipo"]
    if tipo == "fora_do_escopo":
        return AIMessage("Essa não é comigo! Me conta onde você está e para onde quer ir?")
    if tipo == "trajeto":
        campos = ("origem", "destino", "perfil", "inverter")
        nome, args = "planejar_trajeto", {c: intencao[c] for c in campos if intencao.get(c)}
    elif tipo == "estacao":
        nome, args = "consultar_estacao", {"nome": intencao.get("estacao") or ""}
    elif tipo == "linha":
        nome, args = "estacoes_da_linha", {"numero": intencao.get("linha") or ""}
    else:
        nome, args = "status_das_linhas", {}
    return AIMessage("", tool_calls=[{"name": nome, "args": args, "id": f"chamada-{nome}"}])


def agente_de_mentira(proxima_intencao):
    """Função que imita o agente: pede a ferramenta e depois repete o que ela devolveu."""

    def responder(mensagens, redacao: str = "") -> AIMessage:
        if mensagens[0].content == JUDGE_CONVERSA:
            return AIMessage('{"motivo": "simulado", "aprovada": true}')
        if mensagens[0].content == RESPOSTA:
            return AIMessage(redacao)  # vazio: o grafo usa o texto pronto
        if isinstance(mensagens[-1], ToolMessage):
            return AIMessage(mensagens[-1].content)
        return chamada_para(proxima_intencao(mensagens[-1].content))

    return responder


def _intencao_simples(pessoa: str) -> dict:
    achou = re.search(r"(?i)^\s*(?:de\s+)?(.+?)\s+(?:para|pra|até)\s+(.+?)[?.!]*\s*$", pessoa)
    if achou:
        return {"tipo": "trajeto", "origem": achou[1], "destino": achou[2]}
    return {"tipo": "fora_do_escopo"}


def criar_simulado():
    """NÃO é IA: só entende "de X para Y". Serve para testar o grafo."""
    return RunnableLambda(agente_de_mentira(_intencao_simples), name="llm-simulada")
