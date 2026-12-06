"""Memória que viaja com o navegador: outro servidor continua a conversa, e ninguém a altera."""

from app.services.conversa import Assistente
from app.services.memoria import abrir
from app.services.pronta import guardar, obter
from tests.test_assistente import REDE, TARIFAS, llm, trajeto

CHAVE = b"chave-de-teste"


def servidor(*intencoes):
    modelo, _ = llm(*intencoes)
    return Assistente(modelo, REDE, TARIFAS, segredo=CHAVE)


def test_outro_servidor_continua_a_conversa():
    r1 = servidor({"tipo": "trajeto", "destino": "Estação D"}).perguntar("quero ir para a D")
    r2 = servidor({"tipo": "trajeto", "origem": "Estação A"}).perguntar("da A", r1.conversa_id, r1.memoria)
    assert r2.trajeto.destino == "Estação D"


def test_sem_a_memoria_o_outro_servidor_pergunta_de_novo():
    r1 = servidor({"tipo": "trajeto", "destino": "Estação D"}).perguntar("quero ir para a D")
    r2 = servidor({"tipo": "trajeto", "origem": "Estação A"}).perguntar("da A", r1.conversa_id)
    assert r2.trajeto is None


def test_memoria_mexida_de_outra_conversa_ou_de_outra_chave_e_ignorada():
    r = servidor(trajeto()).perguntar("de A para D")
    assert abrir(r.memoria, r.conversa_id, CHAVE)["destino"] == "Estação D"
    corpo, assinatura = r.memoria.split(".")
    for ruim in (f"x{corpo}.{assinatura}", f"{corpo}.{'0' * 64}", "lixo", "á.é", None):
        assert abrir(ruim, r.conversa_id, CHAVE) == {}
    assert abrir(r.memoria, "outra-conversa", CHAVE) == {}
    assert abrir(r.memoria, r.conversa_id, b"outra") == {}


def test_conversa_sem_rota_ainda_pode_continuar_com_a_memoria():
    r1 = servidor({"tipo": "fora_do_escopo"}).perguntar("oi, tudo bem?")
    assert None not in abrir(r1.memoria, r1.conversa_id, CHAVE).values()
    modelo, _ = llm({"tipo": "trajeto", "origem": "Estação A", "destino": "Estação D"})
    eventos = list(Assistente(modelo, REDE, TARIFAS, segredo=CHAVE).transmitir("de A para D", r1.conversa_id, r1.memoria))
    assert eventos[-1][0] == "fim" and eventos[-1][1]["trajeto"]


def test_rede_pronta_carrega_igual(tmp_path):
    arquivo = tmp_path / "rede.pkl"
    guardar(REDE, arquivo)
    lida = obter(arquivo, tmp_path / "nao-existe", tmp_path / "nao-existe")
    assert lida.nomes_oficiais == REDE.nomes_oficiais
    assert obter(None, tmp_path / "nao-existe", arquivo) is None
