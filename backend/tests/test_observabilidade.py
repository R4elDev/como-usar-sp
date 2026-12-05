"""A máscara tem que valer no que realmente sai para o Langfuse."""

import json

import pytest
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.agents.modelos import criar_simulado
from app.observabilidade import mascarar, mascarar_dados, mascarar_spans
from app.services.conversa import Assistente
from tests.test_assistente import REDE, TARIFAS


@pytest.mark.parametrize(
    "entrada,proibido",
    [
        ("meu email é fulano@exemplo.com", "fulano@exemplo.com"),
        ("liga (11) 91234-5678", "91234"),
        ("cpf 123.456.789-09", "456"),
        ("CEP 01310-100", "01310"),
        ("moro na Rua das Flores, 123", "Flores"),
        ("estou na av. Paulista 1000 agora", "1000"),
    ],
)
def test_mascara_dados_pessoais(entrada, proibido):
    assert proibido not in mascarar(entrada)


def test_nomes_de_estacao_continuam_legiveis():
    assert mascarar("de Vila Madalena para a Sé") == "de Vila Madalena para a Sé"


def test_mascara_entra_em_estruturas():
    dados = {"mensagens": [{"content": "Rua X, 10"}], "n": 3}
    assert mascarar_dados(data=dados) == {"mensagens": [{"content": "[endereço]"}], "n": 3}


def _legivel(valor) -> str:
    """Os atributos vão como JSON com acentos escapados: desfaz para poder procurar."""
    try:
        return json.dumps(json.loads(valor), ensure_ascii=False)
    except (TypeError, ValueError):
        return str(valor)


def _exportar(chave: str):
    """Cliente com a nossa máscara; o exportador em memória fica no lugar da rede."""
    saida = InMemorySpanExporter()
    cliente = Langfuse(
        public_key=chave,  # o SDK reaproveita o cliente por chave: uma por teste
        secret_key="sk-teste",
        base_url="http://127.0.0.1:9",
        mask_otel_spans=mascarar_spans,
        span_exporter=saida,
        tracer_provider=TracerProvider(),
    )
    return cliente, saida


def _tudo(spans) -> str:
    """Nome, atributos e eventos: tudo que um span leva para fora."""
    partes = []
    for s in spans:
        partes.append(s.name)
        partes += [_legivel(v) for v in s.attributes.values()]
        partes += [_legivel(v) for e in s.events for v in e.attributes.values()]
    return " ".join(partes)


def test_o_que_sai_para_o_langfuse_tem_um_span_por_no_e_sem_endereco():
    cliente, saida = _exportar("pk-teste-grafo")
    handler = CallbackHandler(public_key="pk-teste-grafo")
    a = Assistente(criar_simulado(), REDE, TARIFAS, handler, cliente)
    r = a.perguntar("de Rua das Acácias, 77 para Estação C", "conversa-12345678")
    cliente.flush()
    spans = saida.get_finished_spans()
    por_nome = {s.name: s for s in spans}
    assert {"responder-mensagem", "grafo", "conversar", "ferramentas", "responder"} <= set(por_nome)
    assert "[endereço]" in _tudo(spans) and "Estação C" in _tudo(spans)
    assert "Acácias" not in _tudo(spans)

    # a raiz mostra só a pergunta (mascarada) e a resposta; o grafo fica um nível abaixo
    raiz = por_nome["responder-mensagem"]
    assert raiz.parent is None
    assert por_nome["grafo"].parent.span_id == raiz.context.span_id
    assert len({s.context.trace_id for s in spans}) == 1
    assert raiz.attributes["langfuse.observation.input"].startswith("de [endereço]")
    assert raiz.attributes["langfuse.observation.output"].split()[0] == r.resposta.split()[0]
    assert raiz.attributes["session.id"] == "conversa-12345678"


def test_mascara_alcanca_metadados_e_instrumentacao_de_fora():
    cliente, saida = _exportar("pk-teste-fora")
    with cliente.start_as_current_observation(name="solto", metadata={"onde": "Rua Árvore, 5"}) as s:
        s._otel_span.set_attribute("outra.biblioteca", "mande para fulano@exemplo.com")
        s._otel_span.set_attribute("outra.lista", ["CEP 01310-100", "Sé"])
    cliente.flush()
    enviado = _tudo(saida.get_finished_spans())
    assert "Árvore" not in enviado and "fulano@" not in enviado and "01310" not in enviado
    assert "Sé" in enviado


def test_erro_dentro_do_turno_nao_leva_endereco():
    cliente, saida = _exportar("pk-teste-erro")
    a = Assistente(criar_simulado(), REDE, TARIFAS, CallbackHandler(public_key="pk-teste-erro"), cliente)
    with pytest.raises(RuntimeError), a.turno("oi", "conversa-87654321"):
        raise RuntimeError("falhou em Rua das Acácias, 77")
    cliente.flush()
    assert "Acácias" not in _tudo(saida.get_finished_spans())


def test_erro_dentro_de_um_no_nao_leva_endereco(monkeypatch):
    def quebrar(*_):
        raise RuntimeError("falhou em Rua das Acácias, 77")

    monkeypatch.setattr("app.graphs.assistente.planejar", quebrar)
    cliente, saida = _exportar("pk-teste-no")
    a = Assistente(criar_simulado(), REDE, TARIFAS, CallbackHandler(public_key="pk-teste-no"), cliente)
    with pytest.raises(RuntimeError):
        a.perguntar("de Estação A para Estação C")
    cliente.flush()
    spans = saida.get_finished_spans()
    assert "planejar" in {s.name for s in spans}
    assert "Acácias" not in _tudo(spans)
