from pathlib import Path

import pytest

from app.services.rotas import Etapa, Trajeto
from app.services.tarifas import calcular, carregar_tabela

TABELA = carregar_tabela(Path(__file__).resolve().parents[2] / "datasets" / "tarifas.json")


def etapa(modal, embarque="X", desembarque="Y", minutos=10.0, rota="R"):
    return Etapa(rota, modal, "s", embarque, desembarque, 3, minutos, 0.0)


def trajeto(*etapas):
    return Trajeto("o", "d", list(etapas), [], sum(e.minutos_viagem for e in etapas))


@pytest.mark.parametrize(
    ("perfil", "metro", "onibus", "integrada"),
    [("comum", 5.40, 5.30, 9.38), ("vale_transporte", 5.92, 5.82, 11.32),
     ("estudante", 2.70, 2.65, 5.35)],
)
def test_valores_oficiais_por_perfil(perfil, metro, onibus, integrada):
    assert calcular(trajeto(etapa("metro")), TABELA, perfil).valor_brl == metro
    assert calcular(trajeto(etapa("onibus")), TABELA, perfil).valor_brl == onibus
    assert calcular(trajeto(etapa("onibus"), etapa("metro")), TABELA, perfil).valor_brl == integrada


def test_troca_conferida_entre_trilhos_nao_cobra_de_novo():
    t = trajeto(etapa("metro", desembarque="Paraíso"), etapa("metro", embarque="Paraíso"))
    r = calcular(t, TABELA)
    assert r.valor_brl == 5.40 and r.observacoes == []


def test_troca_nao_conferida_vira_nao_sei_com_valor_minimo():
    t = trajeto(etapa("trem", desembarque="Lapa (linha 8)"), etapa("trem", "Lapa (linha 7)"))
    r = calcular(t, TABELA)
    assert r.valor_brl is None and r.valor_minimo_brl == 5.40
    assert "Não confirmei" in r.observacoes[0]


def test_tatuape_entre_metro_e_cptm_avisa_o_horario():
    t = trajeto(etapa("metro", desembarque="Tatuapé"), etapa("trem", embarque="Tatuapé"))
    r = calcular(t, TABELA)
    assert r.valor_brl == 5.40 and "10h às 17h" in r.observacoes[0]


def test_onibus_demais_para_a_integracao():
    quatro = [etapa("onibus") for _ in range(4)]
    assert calcular(trajeto(*quatro, etapa("metro")), TABELA).valor_brl is None
    assert calcular(trajeto(*quatro), TABELA).valor_brl == 5.30


def test_vale_transporte_integrado_so_cobre_um_onibus():
    t = trajeto(etapa("onibus"), etapa("onibus"), etapa("metro"))
    assert calcular(t, TABELA, "vale_transporte").valor_brl is None


def test_fora_da_janela_de_tempo():
    assert calcular(trajeto(etapa("onibus", minutos=181)), TABELA).valor_brl is None
    tarde = trajeto(etapa("onibus", minutos=121), etapa("metro"))
    assert calcular(tarde, TABELA).valor_brl is None


def test_toda_resposta_traz_data_e_fonte():
    r = calcular(trajeto(etapa("metro")), TABELA)
    assert r.vigente_desde == "2026-01-06" and r.fonte_url.startswith("https://www.sptrans")


def test_perfil_desconhecido_e_erro():
    with pytest.raises(ValueError):
        calcular(trajeto(etapa("metro")), TABELA, "turista")
