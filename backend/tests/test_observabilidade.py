"""A máscara tem que valer no que realmente sai para o Langfuse."""

import json

import pytest
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.agents.modelos import criar_simulado
from app.observabilidade import mascarar, mascarar_dados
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


def test_o_que_sai_para_o_langfuse_tem_um_span_por_no_e_sem_endereco():
    saida = InMemorySpanExporter()  # no lugar da rede: guarda o que seria enviado
    cliente = Langfuse(
        public_key="pk-teste",
        secret_key="sk-teste",
        base_url="http://127.0.0.1:9",
        mask=mascarar_dados,
        span_exporter=saida,
        tracer_provider=TracerProvider(),
    )
    a = Assistente(criar_simulado(), REDE, TARIFAS, CallbackHandler(public_key="pk-teste"))
    a.perguntar("de Rua das Acácias, 77 para Estação C")
    cliente.flush()
    spans = saida.get_finished_spans()
    enviado = " ".join(_legivel(v) for s in spans for v in s.attributes.values())
    assert {"entender", "supervisor", "responder"} <= {s.name for s in spans}
    assert "[endereço]" in enviado and "Estação C" in enviado
    assert "Acácias" not in enviado
