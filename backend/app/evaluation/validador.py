"""Route Validator: confere o trajeto contra o feed, sem confiar em quem o montou."""

from __future__ import annotations

from itertools import pairwise

from app.schemas.trajeto import Etapa, TrajetoEncontrado
from app.services.grafo import Rede, normalizar


def _etapa_existe(rede: Rede, e: Etapa) -> bool:
    for tid, viagem in rede.feed.trips.items():
        if rede.feed.routes[viagem["rota"]]["curto"] != e.rota or viagem["sentido"] != e.sentido:
            continue
        nomes = [rede.feed.stops[s]["nome"] for s, _ in rede.feed.stop_times.get(tid, [])]
        for i, nome in enumerate(nomes):
            j = i + e.paradas
            if nome == e.embarque and j < len(nomes) and nomes[j] == e.desembarque:
                return True
    return False


def _ligadas(rede: Rede, a: str, b: str) -> bool:
    if normalizar(a) == normalizar(b):
        return True
    destinos = rede.estacoes.get(normalizar(b), set())
    return any(
        aresta["tipo"] == "baldeacao" and vizinho[1] in destinos
        for sid in rede.estacoes.get(normalizar(a), set())
        for _, vizinho, aresta in rede.grafo.out_edges(("P", sid), data=True)
    )


def validar_trajeto(rede: Rede, t: TrajetoEncontrado) -> list[str]:
    """Lista de problemas; vazia = trajeto coerente com os dados."""
    problemas = [
        f"A etapa {e.rota} de {e.embarque} a {e.desembarque} não bate com o feed."
        for e in t.etapas
        if not _etapa_existe(rede, e)
    ]
    problemas += [
        f"Não há ligação conhecida entre {a.desembarque} e {b.embarque}."
        for a, b in pairwise(t.etapas)
        if not _ligadas(rede, a.desembarque, b.embarque)
    ]
    return problemas
