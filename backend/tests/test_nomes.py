"""Como o nome digitado vira estação: abreviações conhecidas funcionam; o resto é recusado com o nome dito.

Usa o fixture sintético (sem GTFS real). "Vila Teste" é um apelido de teste para a Estação D,
então "vl teste" só funciona se a abreviação "vl" -> "vila" estiver certa.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.grafo import achar_estacao, construir_rede
from app.services.gtfs import carregar
from app.tools.estacoes import motivo_sem_trajeto
from app.tools.resolver import resolver

FIXTURE = Path(__file__).parent / "fixtures" / "gtfs"
CURADO = {
    "baldeacao_mesmo_nome": {"segundos": 240, "fonte": "estimado"},
    "nomes_ambiguos": {"avenida paulista": ["Estação A", "Estação C"]},
    "nomes_alternativos": {"Estação D": ["Vila Teste"]},
}
REDE = construir_rede(carregar(FIXTURE), CURADO)


@pytest.mark.parametrize(
    "texto",
    [
        "term. Estação D",
        "Term Estação D",
        "terminal estacao d",
        "est. Estação D",
        "vl teste",
        "Vl. Teste",
        "term. vl teste",  # as duas regras juntas
    ],
)
def test_abreviacoes_conhecidas_encontram_a_estacao(texto):
    achada = achar_estacao(REDE, texto)
    assert achada is not None and achada[0] == "Estação D"


@pytest.mark.parametrize(
    "texto",
    [
        "avenida paulista",  # ambíguo: a pessoa escolhe, não chutamos
        "Rua Estação D, 100",  # endereço não vira estação
        "Estacao Dd",  # erro de digitação não é corrigido sozinho
        "vl Estação D",  # "vl" vira "vila", e não existe "vila estacao d"
        "term Estação Z",  # o nome completo não existe
        "Atlântida",
    ],
)
def test_nomes_recusados_continuam_recusados(texto):
    assert achar_estacao(REDE, texto) is None


def test_ambiguo_continua_perguntando_em_vez_de_escolher():
    r = resolver(REDE, "avenida paulista")
    assert r.nome is None and r.opcoes == ["Estação A", "Estação C"]


def test_erro_de_digitacao_nao_vira_estacao_sozinho():
    r = resolver(REDE, "Estacao Dd")
    assert r.nome is None  # sugestão, se houver, é só pergunta; nunca escolha


def test_motivo_do_trajeto_diz_qual_nome_nao_foi_encontrado():
    motivo = motivo_sem_trajeto(REDE, "Atlântida", "Estação C")
    assert '"Atlântida"' in motivo and '"Estação C"' not in motivo


def test_motivo_do_trajeto_diz_os_dois_quando_os_dois_faltam():
    motivo = motivo_sem_trajeto(REDE, "Atlântida", "term Estação Z")
    assert '"Atlântida" e "term Estação Z"' in motivo


def test_motivo_quando_os_nomes_existem_mas_nao_ha_caminho():
    assert motivo_sem_trajeto(REDE, "Estação A", "Estação D") == (
        "Não achei caminho entre Estação A e Estação D nos dados que tenho."
    )


def cliente():
    app.state.rede = REDE
    return TestClient(app)


def test_trajeto_aceita_terminal_e_vl():
    r = cliente().get("/trajeto", params={"origem": "term. Estação A", "destino": "vl teste"})
    assert r.json()["situacao"] == "trajeto" and r.json()["destino"] == "Estação D"


def test_trajeto_nao_encontrado_diz_qual_nome():
    r = cliente().get("/trajeto", params={"origem": "Atlântida", "destino": "Estação C"})
    corpo = r.json()
    assert corpo["situacao"] == "nao_encontrado" and '"Atlântida"' in corpo["motivo"]


def test_estacao_desconhecida_diz_qual_nome():
    r = cliente().get("/estacoes/Atlântida")
    assert r.status_code == 404 and '"Atlântida"' in r.json()["detail"]


def test_estacao_com_abreviacao_responde():
    r = cliente().get("/estacoes/term. Estação D")
    assert r.status_code == 200 and r.json()["nome"] == "Estação D"
