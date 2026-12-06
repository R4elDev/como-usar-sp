"""Uma conversa de ponta a ponta: junta o grafo, a memória e o rastreio."""

from __future__ import annotations

import logging
import queue
import secrets
import threading
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager

from langfuse import propagate_attributes
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from app.graphs.assistente import montar_grafo
from app.schemas.conversa import RespostaConversa, Turno
from app.schemas.trajeto import Baldeacao, Etapa, Tarifa, TrajetoEncontrado
from app.services.grafo import Rede
from app.services.memoria import abrir, selar

_TIPOS_DO_ESTADO = (Turno, TrajetoEncontrado, Etapa, Baldeacao, Tarifa)

log = logging.getLogger(__name__)

COMECO = "Lendo sua mensagem"
FALHA = "Tive um problema para responder. Pode tentar de novo?"


def _proximo_passo(no: str, saida: dict) -> str | None:
    """O que dizer à pessoa quando um nó termina: o que vem agora."""
    if no == "conversar":
        return "Consultando os dados" if saida.get("proximo") == "ferramentas" else None
    if no == "ferramentas":
        return "Calculando o caminho" if saida.get("proximo") == "planejar" else "Escrevendo a resposta"
    if no == "planejar":
        return "Calculando a tarifa" if saida.get("trajeto") else None
    if no == "tarifar":
        return "Conferindo o trajeto"
    if no == "validar":
        return "Escrevendo a resposta"
    return None


class Assistente:
    def __init__(self, llm, rede: Rede, tarifas: dict, rastreio=None, cliente=None, lugares=None, segredo=None):
        # memória em processo: some quando o servidor reinicia (ADR-014)
        memoria = InMemorySaver(
            serde=JsonPlusSerializer(
                allowed_msgpack_modules=[(t.__module__, t.__name__) for t in _TIPOS_DO_ESTADO]
            )
        )
        self.grafo = montar_grafo(llm, rede, tarifas, memoria, lugares)
        self.segredo = segredo or secrets.token_bytes(32)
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

    def entrada(self, mensagem: str, conversa_id: str, memoria: str | None) -> dict:
        """O que entra no grafo. A memória devolvida pelo navegador, se válida, vale mais."""
        return {"mensagem": mensagem, **abrir(memoria, conversa_id, self.segredo)}

    def perguntar(
        self, mensagem: str, conversa_id: str | None = None, memoria: str | None = None
    ) -> RespostaConversa:
        conversa_id = conversa_id or str(uuid.uuid4())
        try:
            with self.turno(mensagem, conversa_id) as (config, registrar):
                estado = self.grafo.invoke(self.entrada(mensagem, conversa_id, memoria), config)
                registrar(estado["resposta"])
        finally:
            self.enviar_rastros()
        return self._resposta(conversa_id, estado)

    def enviar_rastros(self) -> None:
        """Hospedagem sem estado congela o processo depois da resposta: os traces saem antes."""
        if self.cliente:
            try:
                self.cliente.flush()
            except Exception as erro:  # noqa: BLE001 - rastro perdido não pode derrubar a conversa
                log.warning("não consegui enviar os rastros: %s", type(erro).__name__)

    def _resposta(self, conversa_id: str, estado: dict) -> RespostaConversa:
        return RespostaConversa(
            conversa_id=conversa_id,
            situacao=estado["situacao"],
            resposta=estado["resposta"],
            trajeto=estado.get("trajeto"),
            memoria=selar(conversa_id, estado, self.segredo),
        )

    def transmitir(
        self, mensagem: str, conversa_id: str | None = None, memoria: str | None = None
    ) -> Iterator[tuple[str, dict]]:
        """Eventos da conversa à medida que o grafo anda: inicio, etapa, trajeto, fim ou erro.

        O texto da IA só sai no "fim", depois de conferido: nada que possa ser rejeitado é
        mostrado antes. O trajeto sai mais cedo porque é calculado e validado por código.
        """
        conversa_id = conversa_id or str(uuid.uuid4())
        fila: queue.Queue = queue.Queue()

        def rodar():
            # o grafo roda inteiro numa só thread: o contexto do trace não pode pular de uma
            # para outra, o que aconteceria se o servidor consumisse o gerador diretamente
            try:
                with self.turno(mensagem, conversa_id) as (config, registrar):
                    trajeto = None
                    for passo in self.grafo.stream(
                        self.entrada(mensagem, conversa_id, memoria), config, stream_mode="updates"
                    ):
                        for no, saida in passo.items():
                            saida = saida or {}
                            trajeto = saida.get("trajeto") or trajeto
                            if no == "validar" and not saida.get("problemas"):
                                fila.put(("trajeto", trajeto.model_dump(mode="json")))
                            if texto := _proximo_passo(no, saida):
                                fila.put(("etapa", {"no": no, "texto": texto}))
                    estado = self.grafo.get_state(config).values
                    registrar(estado["resposta"])
                fila.put(("fim", self._resposta(conversa_id, estado).model_dump(mode="json")))
            except Exception as erro:  # noqa: BLE001 - quem ouve recebe um aviso, nunca o erro cru
                log.error("falha ao transmitir: %s", type(erro).__name__)
                fila.put(("erro", {"mensagem": FALHA}))
            finally:
                self.enviar_rastros()  # a resposta só termina depois, para o servidor não congelar antes
                fila.put(None)

        yield "inicio", {"conversa_id": conversa_id, "texto": COMECO}
        threading.Thread(target=rodar, daemon=True).start()
        while (evento := fila.get()) is not None:
            yield evento
