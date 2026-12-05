"""Conversa por SSE: ordem dos eventos, erro sem vazamento e um trace por mensagem."""

import json

from fastapi.testclient import TestClient
from langchain_core.runnables import RunnableLambda
from langfuse.langchain import CallbackHandler

from app.agents.modelos import criar_simulado
from app.main import app
from app.services.conversa import Assistente
from tests.test_assistente import REDE, TARIFAS, assistente, trajeto
from tests.test_observabilidade import _exportar, _tudo


def eventos(a, mensagem="de A para D", conversa_id=None):
    anterior = getattr(app.state, "assistente", None)
    app.state.assistente = a
    try:
        pedido = {"mensagem": mensagem, "conversa_id": conversa_id}
        r = TestClient(app).post("/conversa/stream", json=pedido)
    finally:
        app.state.assistente = anterior
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
    blocos = [b.split("\n") for b in r.text.strip().split("\n\n")]
    return [(t.removeprefix("event: "), json.loads(d.removeprefix("data: "))) for t, d in blocos]


def test_ordem_dos_eventos_e_trajeto_antes_do_texto():
    a, _ = assistente(trajeto())
    recebidos = eventos(a)
    tipos = [t for t, _ in recebidos]
    assert tipos[0] == "inicio" and tipos[-1] == "fim"
    assert tipos.index("trajeto") < tipos.index("fim")
    fim = recebidos[-1][1]
    assert fim["situacao"] == "respondido" and fim["conversa_id"] == recebidos[0][1]["conversa_id"]
    assert dict(recebidos)["trajeto"]["tarifa"] == fim["trajeto"]["tarifa"]


def test_pergunta_sem_trajeto_nao_emite_trajeto():
    a, _ = assistente({"tipo": "status"})
    tipos = [t for t, _ in eventos(a, "a linha 1 está parada?")]
    assert "trajeto" not in tipos and tipos[-1] == "fim"


def test_conversa_continua_pelo_stream():
    # a rede de teste só tem viagens de ida: a continuação troca o destino e mantém a origem
    a, _ = assistente(trajeto(), {"tipo": "trajeto", "destino": "Estação B"})
    primeiro = eventos(a)[-1][1]
    segundo = eventos(a, "e se for para a B?", primeiro["conversa_id"])[-1][1]
    assert segundo["trajeto"]["origem"] == primeiro["trajeto"]["origem"]
    assert segundo["trajeto"]["destino"] == "Estação B"


def test_erro_inesperado_vira_evento_sem_detalhe():
    a = Assistente(RunnableLambda(lambda _: None), REDE, TARIFAS)

    def quebrar(*args, **kwargs):
        raise RuntimeError("segredo interno na Rua X, 10")

    a.grafo.stream = quebrar
    tipo, dados = eventos(a)[-1]
    assert tipo == "erro" and "segredo" not in dados["mensagem"]


def test_stream_gera_um_trace_com_a_mascara():
    cliente, saida = _exportar("pk-stream")
    rastreio = CallbackHandler(public_key="pk-stream")
    a = Assistente(criar_simulado(), REDE, TARIFAS, rastreio, cliente)
    list(a.transmitir("de Rua das Flores, 123 para Estação D"))
    cliente.flush()
    spans = saida.get_finished_spans()
    assert len({s.context.trace_id for s in spans}) == 1
    assert [s.name for s in spans if s.parent is None] == ["responder-mensagem"]
    assert "grafo" in [s.name for s in spans]
    assert "Flores" not in _tudo(spans)
