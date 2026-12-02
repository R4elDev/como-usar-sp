from pathlib import Path

from app.services.distancias import acumular
from app.services.grafo import construir_rede, headway_medio
from app.services.gtfs import carregar
from app.services.rotas import planejar

FIXTURE = Path(__file__).parent / "fixtures" / "gtfs"
CURADO = {
    "baldeacao_mesmo_nome": {"segundos": 240, "fonte": "estimado"},
    "nomes_alternativos": {"Estação D": ["fim da linha"]},
}


def rede():
    return construir_rede(carregar(FIXTURE), CURADO)


def test_headway_pondera_pela_duracao_da_faixa():
    # 6h-8h a cada 5 min (2h) e 8h-20h a cada 15 min (12h)
    medio, padrao = headway_medio([(21600, 28800, 300), (28800, 72000, 900)])
    assert not padrao
    assert medio == round((7200 * 300 + 43200 * 900) / 50400)


def test_linha_unica_soma_espera_e_viagem():
    t = planejar(rede(), "Estação A", "Estação C")
    # espera 300/2 = 150s + viagem 300s = 7,5 min, sem baldeação
    assert t.minutos_total == 7.5
    assert t.num_baldeacoes == 0 and len(t.etapas) == 1
    assert t.etapas[0].paradas == 2


def test_baldeacao_cobra_caminhada_e_nova_espera():
    t = planejar(rede(), "Estação A", "Estação D")
    # espera 150 + A->B 120 + caminhada 240 + espera 300 + B->D 240 = 1050s
    assert t.minutos_total == 17.5
    assert t.num_baldeacoes == 1 and len(t.etapas) == 2
    assert t.baldeacoes[0].fonte == "estimado"


def test_apelido_resolve_para_a_estacao():
    assert planejar(rede(), "Estação A", "fim da linha").destino == "Estação D"


def test_estacao_inexistente_devolve_none():
    assert planejar(rede(), "Estação A", "Estação Fantasma") is None


def test_troca_de_linha_na_mesma_parada_conta_como_baldeacao():
    # M1 termina em C e M3 sai do mesmo código de parada
    t = planejar(rede(), "Estação A", "Estação E")
    assert len(t.etapas) == 2
    assert t.num_baldeacoes == 1
    assert t.baldeacoes[0].estacao == "Estação C" and t.baldeacoes[0].minutos == 0


VELOCIDADES = {"padrao": {"metro": {"kmh": 36, "fonte": "estimado"}}, "por_rota": {}}


def test_distancias_vem_do_tracado_e_sem_tracado_usa_linha_reta():
    feed = carregar(FIXTURE)
    assert feed.distancias["M1-0"] == [0, 2000, 5000]
    reta = feed.distancias["M2-0"]  # o shape 2 não existe no fixture
    assert reta[0] == 0 and 2900 < reta[1] < 3100


def test_tempo_de_trilho_respeita_a_distancia():
    r = construir_rede(carregar(FIXTURE), {**CURADO, "velocidades_comerciais": VELOCIDADES})
    etapa = planejar(r, "Estação A", "Estação C").etapas[0]
    # 36 km/h = 10 m/s -> 5000 m = 500 s = 8,3 min (o feed dizia 5 min)
    assert etapa.minutos_viagem == 8.3
    assert etapa.fonte_tempo == "estimado"


def test_sem_velocidade_curada_mantem_o_tempo_do_feed():
    etapa = planejar(rede(), "Estação A", "Estação C").etapas[0]
    assert etapa.minutos_viagem == 5.0 and etapa.fonte_tempo == "feed GTFS"


def test_tracado_menor_que_a_linha_reta_e_ignorado():
    paradas = [(-23.55, -46.63), (-23.56, -46.64)]  # ~1,5 km em linha reta
    tracado = [(-23.55, -46.63, 0), (-23.56, -46.64, 30)]
    assert 1400 < acumular(paradas, tracado)[1] < 1600


def test_caminhada_antes_de_embarcar_nao_esconde_a_troca_seguinte():
    curado = {"baldeacoes_manuais": [{"de": "Estação D", "para": "Estação A", "segundos": 60,
                                      "fonte": "estimado"}]}
    t = planejar(construir_rede(carregar(FIXTURE), curado), "Estação D", "Estação E")
    assert [b.estacao for b in t.baldeacoes] == ["Estação D", "Estação C"]
    assert t.num_baldeacoes == 1
