from pathlib import Path

from app.services.gtfs import carregar, validar

FIXTURE = Path(__file__).parent / "fixtures" / "gtfs"


def test_carrega_e_valida_fixture():
    feed = carregar(FIXTURE)
    rel = validar(feed)
    assert rel["erros"] == []
    assert rel["por_modal"] == {"metro": 3}
    assert feed.stop_times["M1-0"] == [("A", 0), ("B", 120), ("C", 300)]
    assert feed.frequencies["M1-0"] == [(0, 86340, 300)]
