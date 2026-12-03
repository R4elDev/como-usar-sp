"""Uma conversa de ponta a ponta: junta o grafo, a memória e o rastreio."""

from __future__ import annotations

import uuid

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from app.graphs.assistente import montar_grafo
from app.schemas.conversa import Intencao, RespostaConversa, Turno
from app.schemas.trajeto import Baldeacao, Etapa, Tarifa, TrajetoEncontrado
from app.services.grafo import Rede

_TIPOS_DO_ESTADO = (Intencao, Turno, TrajetoEncontrado, Etapa, Baldeacao, Tarifa)


class Assistente:
    def __init__(self, llm, rede: Rede, tarifas: dict, rastreio=None):
        # memória em processo: some quando o servidor reinicia (ADR-014)
        memoria = InMemorySaver(
            serde=JsonPlusSerializer(
                allowed_msgpack_modules=[(t.__module__, t.__name__) for t in _TIPOS_DO_ESTADO]
            )
        )
        self.grafo = montar_grafo(llm, rede, tarifas, memoria)
        self.rastreio = rastreio

    def configuracao(self, conversa_id: str) -> dict:
        cfg: dict = {"configurable": {"thread_id": conversa_id}, "run_name": "como-usar-sp"}
        if self.rastreio:
            cfg["callbacks"] = [self.rastreio]
            cfg["metadata"] = {"langfuse_session_id": conversa_id}
        return cfg

    def perguntar(self, mensagem: str, conversa_id: str | None = None) -> RespostaConversa:
        conversa_id = conversa_id or str(uuid.uuid4())
        estado = self.grafo.invoke({"mensagem": mensagem}, self.configuracao(conversa_id))
        return RespostaConversa(
            conversa_id=conversa_id,
            situacao=estado["situacao"],
            resposta=estado["resposta"],
            trajeto=estado.get("trajeto"),
        )
