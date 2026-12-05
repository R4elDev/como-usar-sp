"""Ferramentas de consulta: respondem só com o que está no feed e na camada curada.

São funções puras sobre a Rede, para a API usar agora e os nós do grafo de IA usarem depois.
"""

from __future__ import annotations

from app.services.grafo import Rede, achar_estacao, normalizar

TRILHOS = ("metro", "trem")


def _viagens(rede: Rede, rota_id: str) -> list[str]:
    return sorted(t for t, v in rede.feed.trips.items() if v["rota"] == rota_id)


def listar_linhas(rede: Rede, modais: tuple[str, ...] = TRILHOS) -> list[dict]:
    return [
        {
            "linha": r["curto"],
            "modal": r["modal"],
            "nome": r["longo"],
            "sentidos": sorted({rede.feed.trips[t]["sentido"] for t in _viagens(rede, rid)}),
        }
        for rid, r in sorted(rede.feed.routes.items())
        if r["modal"] in modais
    ]


def estacoes_da_linha(rede: Rede, linha: str) -> dict | None:
    """Estações em ordem. Aceita "METRÔ L1" ou só "L1". None = linha desconhecida."""
    chave = normalizar(linha)
    for rid, r in rede.feed.routes.items():
        nome = normalizar(r["curto"])
        if r["modal"] in TRILHOS and chave in (nome, nome.split()[-1]):
            viagem = _viagens(rede, rid)[0]
            return {
                "linha": r["curto"],
                "modal": r["modal"],
                "sentido": rede.feed.trips[viagem]["sentido"],
                "estacoes": [rede.feed.stops[s]["nome"] for s, _ in rede.feed.stop_times[viagem]],
            }
    return None


def motivo_sem_trajeto(rede: Rede, origem: str, destino: str) -> str:
    """Diz qual nome não foi reconhecido, ou que não há caminho entre nomes que existem."""
    faltam = [t for t in (origem, destino) if achar_estacao(rede, t) is None]
    if faltam:
        nomes = " e ".join(f'"{t}"' for t in faltam)
        return (
            f"Não encontrei {nomes} entre as estações de metrô e trem. "
            "Ainda não busco endereços nem pontos de ônibus."
        )
    return f"Não achei caminho entre {origem} e {destino} nos dados que tenho."


def consultar_estacao(rede: Rede, texto: str) -> dict | None:
    """Linhas que passam na estação e ligações a pé conhecidas. None = não conhecemos."""
    achada = achar_estacao(rede, texto)
    if achada is None:
        return None
    nome, ids = achada
    linhas: set[str] = set()
    ligacoes: dict[str, dict] = {}
    for sid in ids:
        for _, vizinho, aresta in rede.grafo.out_edges(("P", sid), data=True):
            if aresta["tipo"] == "embarque":
                rota = rede.feed.routes[aresta["rota"]]
                if rota["modal"] in TRILHOS:
                    linhas.add(rota["curto"])
            elif aresta["tipo"] == "baldeacao" and vizinho[1] not in ids:
                outra = rede.feed.stops[vizinho[1]]["nome"]
                ligacoes[outra] = {
                    "estacao": outra,
                    "minutos": round(aresta["custo"] / 60, 1),
                    "fonte": aresta["fonte"],
                }
    return {"nome": nome, "linhas": sorted(linhas), "ligacoes": list(ligacoes.values())}
