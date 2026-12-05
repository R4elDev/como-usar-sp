"""O conjunto de avaliação está completo e o conferidor pega o que deve pegar."""

import pytest

from app.evaluation.deterministicas import CATEGORIAS_OBRIGATORIAS, carregar_cenarios, conferir
from app.main import CURADO, GTFS_DIR
from app.schemas.conversa import Intencao, RespostaConversa
from app.services.grafo import carregar_curado, construir_rede
from app.services.gtfs import carregar
from avaliar import rodar, sem_dados


def test_cenarios_cobrem_as_categorias_obrigatorias():
    cenarios = carregar_cenarios()
    assert CATEGORIAS_OBRIGATORIAS <= {c["categoria"] for c in cenarios}
    ids = [c["id"] for c in cenarios]
    assert len(ids) == len(set(ids))
    for c in cenarios:
        for turno in c["turnos"]:
            Intencao.model_validate(turno["intencao"])
            assert turno["esperado"]["situacao"]


def test_conferidor_aponta_situacao_texto_e_trajeto_ausente():
    r = RespostaConversa(conversa_id="teste-123", situacao="respondido", resposta="operação normal")
    falhas = conferir(r, {"situacao": "nao_sei", "nao_contem": ["Operação normal"]}, None)
    assert len(falhas) == 2
    assert "não trouxe trajeto" in conferir(r, {"situacao": "respondido", "linhas": ["x"]}, None)


def test_sem_dados_a_api_nao_inventa():
    assert sem_dados() == []


@pytest.mark.skipif(not GTFS_DIR.exists(), reason="precisa do GTFS, que fica fora do Git")
def test_codigo_aprova_todos_os_cenarios_com_a_intencao_certa():
    rede = construir_rede(carregar(GTFS_DIR), carregar_curado(CURADO))
    assert {r["id"]: r["falhas"] for r in rodar(rede) if r["falhas"]} == {}
