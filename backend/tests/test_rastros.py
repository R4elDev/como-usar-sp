"""Os traces são enviados ao fim de cada mensagem, não só quando o servidor desliga."""

from unittest.mock import MagicMock

from app.services.conversa import Assistente
from tests.test_assistente import REDE, TARIFAS, llm, trajeto


def assistente(cliente):
    modelo, _ = llm(trajeto())
    return Assistente(modelo, REDE, TARIFAS, cliente=cliente)


def test_envia_ao_fim_de_cada_mensagem():
    cliente = MagicMock()
    assistente(cliente).perguntar("de A para D")
    assert cliente.flush.call_count == 1
    list(assistente(cliente).transmitir("de A para D"))
    assert cliente.flush.call_count == 2


def test_falha_no_envio_nao_derruba_a_conversa():
    cliente = MagicMock()
    cliente.flush.side_effect = RuntimeError("fora do ar")
    assert assistente(cliente).perguntar("de A para D").trajeto
