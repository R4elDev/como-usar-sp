from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.services.grafo import construir_rede
from app.services.gtfs import carregar

FIXTURE = Path(__file__).parent / "fixtures" / "gtfs"
CURADO = {"baldeacao_mesmo_nome": {"segundos": 240, "fonte": "estimado"}}


def cliente():
    app.state.rede = construir_rede(carregar(FIXTURE), CURADO)
    return TestClient(app)


def test_lista_linhas_de_trilhos():
    r = cliente().get("/linhas")
    assert [x["linha"] for x in r.json()] == ["Linha 1", "Linha 2", "Linha 3"]


def test_estacoes_da_linha_em_ordem():
    r = cliente().get("/linhas/Linha 1/estacoes")
    assert r.json()["estacoes"] == ["Estação A", "Estação B", "Estação C"]


def test_estacao_mostra_as_linhas():
    r = cliente().get("/estacoes/estacao b")
    assert r.json()["linhas"] == ["Linha 1", "Linha 2"]


def test_desconhecidos_devolvem_404():
    c = cliente()
    assert c.get("/estacoes/Atlantida").status_code == 404
    assert c.get("/linhas/L99/estacoes").status_code == 404


def test_trajeto_traz_tarifa_por_perfil():
    r = cliente().get(
        "/trajeto",
        params={"origem": "Estação A", "destino": "Estação C", "perfil": "estudante"},
    )
    tarifa = r.json()["tarifa"]
    assert tarifa["valor_brl"] == 2.70 and tarifa["vigente_desde"] == "2026-01-06"
