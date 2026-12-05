"""Uma conversa de ponta a ponta: junta o grafo, a memória e o rastreio."""

from __future__ import annotations

import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager

from langfuse import propagate_attributes
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from app.graphs.assistente import montar_grafo
from app.schemas.conversa import Intencao, RespostaConversa, Turno
from app.schemas.trajeto import Baldeacao, Etapa, Tarifa, TrajetoEncontrado
from app.services.grafo import Rede

_TIPOS_DO_ESTADO = (Intencao, Turno, TrajetoEncontrado, Etapa, Baldeacao, Tarifa)


class Assistente:
    def __init__(self, llm, rede: Rede, tarifas: dict, rastreio=None, cliente=None):
        # memória em processo: some quando o servidor reinicia (ADR-014)
        memoria = InMemorySaver(
            serde=JsonPlusSerializer(
                allowed_msgpack_modules=[(t.__module__, t.__name__) for t in _TIPOS_DO_ESTADO]
            )
        )
        self.grafo = montar_grafo(llm, rede, tarifas, memoria)
        self.rastreio = rastreio
        self.cliente = cliente

    def configuracao(self, conversa_id: str) -> dict:
        cfg: dict = {"configurable": {"thread_id": conversa_id}, "run_name": "grafo"}
        if self.rastreio:
            cfg["callbacks"] = [self.rastreio]
            cfg["metadata"] = {"langfuse_session_id": conversa_id}
        return cfg

    @contextmanager
    def turno(self, mensagem: str, conversa_id: str) -> Iterator[tuple[dict, Callable[[str], None]]]:
        """Um trace por mensagem, com só a pergunta e a resposta na raiz.

        Entrega a config do grafo e a função que registra a resposta. O estado inteiro continua
        disponível um nível abaixo, no span "grafo".
        """
        config = self.configuracao(conversa_id)
        if not self.cliente:
            yield config, lambda resposta: None
            return
        falha = None
        with (
            propagate_attributes(session_id=conversa_id, trace_name="responder-mensagem"),
            self.cliente.start_as_current_observation(
                name="responder-mensagem", as_type="span", input=mensagem
            ) as raiz,
        ):
            try:
                yield config, lambda resposta: raiz.update(output=resposta)
            except Exception as erro:  # noqa: BLE001 - é relançado logo abaixo
                # se o erro atravessar o span, a mensagem vira "evento", que a máscara não alcança
                falha = erro
                raiz.update(level="ERROR", status_message=type(erro).__name__)
        if falha:
            raise falha

    def perguntar(self, mensagem: str, conversa_id: str | None = None) -> RespostaConversa:
        conversa_id = conversa_id or str(uuid.uuid4())
        with self.turno(mensagem, conversa_id) as (config, registrar):
            estado = self.grafo.invoke({"mensagem": mensagem}, config)
            registrar(estado["resposta"])
        return RespostaConversa(
            conversa_id=conversa_id,
            situacao=estado["situacao"],
            resposta=estado["resposta"],
            trajeto=estado.get("trajeto"),
        )
