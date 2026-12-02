from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.services.grafo import construir_rede
from app.services.gtfs import carregar

FIXTURE = Path(__file__).parent / "fixtures" / "gtfs"
CURADO = {"baldeacao_mesmo_nome": {"segundos": 240, "fonte": "estimado"}}


def cliente():
    # sem "with": o lifespan (que lê o GTFS real) não roda; injetamos a rede do fixture
    app.state.rede = construir_rede(carregar(FIXTURE), CURADO)
    return TestClient(app)


def test_trajeto_com_baldeacao():
    r = cliente().get("/trajeto", params={"origem": "Estação A", "destino": "Estação D"})
    corpo = r.json()
    assert r.status_code == 200 and corpo["encontrado"] is True
    assert corpo["num_baldeacoes"] == 1 and corpo["minutos_total"] == 17.5
    assert "aviso" in corpo


def test_estacao_desconhecida_nao_inventa():
    r = cliente().get("/trajeto", params={"origem": "Estação A", "destino": "Lugar Nenhum"})
    assert r.status_code == 200 and r.json()["encontrado"] is False


def test_sem_dados_devolve_503():
    app.state.rede = None
    r = TestClient(app).get("/trajeto", params={"origem": "A", "destino": "B"})
    assert r.status_code == 503


def test_origem_igual_ao_destino_avisa():
    r = cliente().get("/trajeto", params={"origem": "Estação A", "destino": "estacao a"})
    corpo = r.json()
    assert corpo["mesma_estacao"] is True and "etapas" not in corpo


def test_cada_resposta_diz_a_sua_situacao():
    c = cliente()
    casos = {"Estação D": "trajeto", "Estação A": "mesma_estacao", "Nada": "nao_encontrado"}
    for destino, situacao in casos.items():
        r = c.get("/trajeto", params={"origem": "Estação A", "destino": destino})
        assert r.json()["situacao"] == situacao


def test_entrada_invalida_e_recusada():
    c = cliente()
    for ruim in ["", "   ", "x" * 101]:
        r = c.get("/trajeto", params={"origem": ruim, "destino": "Estação A"})
        assert r.status_code == 422, repr(ruim)


def test_contrato_aparece_na_documentacao():
    esquemas = cliente().get("/openapi.json").json()["components"]["schemas"]
    assert {"TrajetoEncontrado", "MesmaEstacao", "NaoEncontrado"} <= set(esquemas)
