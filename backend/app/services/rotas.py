"""Planejador: acha o caminho de menor tempo entre duas estações e conta em etapas."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import pairwise

import networkx as nx

from app.services.grafo import Rede, achar_estacao


@dataclass
class Etapa:
    rota: str
    modal: str
    sentido: str
    embarque: str
    desembarque: str
    paradas: int
    minutos_viagem: float
    minutos_espera: float
    fonte_tempo: str = "feed GTFS"


@dataclass
class Baldeacao:
    estacao: str
    minutos: float
    fonte: str


@dataclass
class Trajeto:
    origem: str
    destino: str
    etapas: list[Etapa] = field(default_factory=list)
    baldeacoes: list[Baldeacao] = field(default_factory=list)
    minutos_total: float = 0.0

    @property
    def num_baldeacoes(self) -> int:
        # toda troca de veículo é uma baldeação, com ou sem caminhada entre paradas
        return max(len(self.etapas) - 1, 0)


def planejar(rede: Rede, origem: str, destino: str) -> Trajeto | None:
    """None = estação desconhecida ou sem caminho. Quem chama diz que não sabe; nunca inventa."""
    o = achar_estacao(rede, origem)
    d = achar_estacao(rede, destino)
    if o is None or d is None:
        return None
    nome_o, ids_o = o
    nome_d, ids_d = d
    g = rede.grafo

    fontes = [("P", s) for s in ids_o if ("P", s) in g]
    alvos = [("P", s) for s in ids_d if ("P", s) in g]
    if not fontes or not alvos:
        return None

    dist = nx.multi_source_dijkstra_path_length(g, fontes, weight="custo")
    alcancaveis = [a for a in alvos if a in dist]
    if not alcancaveis:
        return None
    melhor = min(alcancaveis, key=dist.get)
    _, caminho = nx.multi_source_dijkstra(g, fontes, target=melhor, weight="custo")
    return _contar(rede, caminho, nome_o, nome_d)


def _contar(rede: Rede, caminho: list, nome_o: str, nome_d: str) -> Trajeto:
    g = rede.grafo
    stops = rede.feed.stops
    t = Trajeto(origem=nome_o, destino=nome_d)
    atual: Etapa | None = None
    andou = False  # houve caminhada desde o último desembarque?

    for a, b in pairwise(caminho):
        e = g.edges[a, b]
        if e["tipo"] == "embarque":
            rota = rede.feed.routes[e["rota"]]
            parada = stops[a[1]]["nome"]
            # troca sem caminhada: as duas linhas usam o mesmo código de parada no feed
            if t.etapas and not andou:
                t.baldeacoes.append(Baldeacao(parada, 0.0, "mesma parada no feed"))
            andou = False
            atual = Etapa(rota["curto"], rota["modal"], e["sentido"], parada, parada, 0, 0.0,
                          round(e["custo"] / 60, 1))
        elif e["tipo"] == "viagem" and atual:
            atual.paradas += 1
            atual.fonte_tempo = e["fonte_tempo"]
            atual.minutos_viagem += e["custo"] / 60
        elif e["tipo"] == "desembarque" and atual:
            atual.desembarque = stops[b[1]]["nome"]
            atual.minutos_viagem = round(atual.minutos_viagem, 1)
            t.etapas.append(atual)
            atual = None
        elif e["tipo"] == "baldeacao":
            andou = True
            t.baldeacoes.append(Baldeacao(stops[a[1]]["nome"], e["custo"] / 60, e["fonte"]))

    t.minutos_total = round(
        sum(x.minutos_viagem + x.minutos_espera for x in t.etapas)
        + sum(x.minutos for x in t.baldeacoes),
        1,
    )
    return t
