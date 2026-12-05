"""Lugar que não é estação: o mapa de mentira devolve coordenadas; nada sai para a rede."""

import io
import json

import pytest

from app.services.conversa import Assistente
from app.tools.lugares import Lugar, MapaIndisponivel, Nominatim, combina, estacao_mais_proxima
from tests.test_assistente import REDE, TARIFAS, llm, trajeto


def parada(nome):
    sid = REDE.estacoes[next(k for k, v in REDE.nomes_oficiais.items() if v == nome and k in REDE.estacoes)]
    return REDE.feed.stops[next(iter(sid))]


def perto_de(nome):
    p = parada(nome)
    return Lugar("Loja Mil", "Rua Um 10, Centro", p["lat"] + 0.0001, p["lon"])


def conversar(lugares, *intencoes):
    modelo, _ = llm(*intencoes)
    return Assistente(modelo, REDE, TARIFAS, lugares=lugares)


def test_destino_que_e_lugar_vira_rota_ate_a_estacao_mais_proxima():
    a = conversar(lambda _: perto_de("Estação D"), trajeto(destino="loja mil"))
    r = a.perguntar("de A para a loja mil")
    assert r.trajeto.destino == "Estação D"
    assert "Loja Mil (Rua Um 10, Centro)" in r.trajeto.lugares[0] and "linha reta" in r.resposta
    assert "OpenStreetMap" in r.resposta


def test_a_nota_do_lugar_espera_a_origem_chegar():
    a = conversar(
        lambda _: perto_de("Estação D"),
        {"tipo": "trajeto", "destino": "loja mil"},
        {"tipo": "trajeto", "origem": "Estação A"},
    )
    r1 = a.perguntar("quero ir na loja mil")
    assert "Loja Mil" in r1.resposta and "De qual estação" in r1.resposta
    assert a.perguntar("saio da A", r1.conversa_id).trajeto.lugares


def test_nota_some_quando_o_destino_vira_estacao():
    a = conversar(lambda _: perto_de("Estação D"), trajeto(destino="loja mil"), {"tipo": "trajeto", "destino": "Estação C"})
    r1 = a.perguntar("de A para a loja mil")
    assert a.perguntar("melhor a C", r1.conversa_id).trajeto.lugares == []


@pytest.mark.parametrize(
    "mapa,esperado",
    [
        (lambda _: None, "nem no mapa"),
        (lambda _: Lugar("Longe", "", 0.0, 0.0), "É longe"),
    ],
)
def test_lugar_que_nao_serve_nao_vira_rota(mapa, esperado):
    r = conversar(mapa, trajeto(destino="xyz")).perguntar("de A para xyz")
    assert r.trajeto is None and esperado in r.resposta


def test_mapa_fora_do_ar_e_dito():
    def cair(_):
        raise MapaIndisponivel

    r = conversar(cair, trajeto(destino="xyz")).perguntar("de A para xyz")
    assert "Não consegui consultar o mapa" in r.resposta


def test_nominatim_limita_a_regiao_identifica_o_programa_e_guarda_a_resposta():
    pedidos = []

    def abrir(pedido, timeout):
        pedidos.append(pedido)
        return io.BytesIO(json.dumps([{"name": "Loja", "display_name": "Loja, SP", "lat": "-23.5", "lon": "-46.6",
                                       "address": {"road": "Rua Um", "house_number": "10", "city": "São Paulo"}}]).encode())

    mapa = Nominatim(abrir)
    assert mapa("Loja").endereco == "Rua Um 10, São Paulo"
    mapa("  loja ")
    assert len(pedidos) == 1 and "bounded=1" in pedidos[0].full_url
    assert pedidos[0].get_header("User-agent") == "transit-prototype/0.1"


@pytest.mark.parametrize(
    "procurado,achado,vale",
    [
        ("mec 1000", {"display_name": "Praça MEC, São Paulo"}, False),
        ("mercado municipal", {"display_name": "Mercado Municipal de São Paulo, Sé"}, True),
        ("allianz parque", {"display_name": "Nubank Parque", "namedetails": {"old_name": "Allianz Parque"}}, True),
    ],
)
def test_so_aceita_resultado_com_as_palavras_pedidas(procurado, achado, vale):
    assert combina(procurado, achado) is vale


def test_estacao_mais_proxima_e_a_do_ponto():
    assert estacao_mais_proxima(REDE, perto_de("Estação C"))[0] == "Estação C"
