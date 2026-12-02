"""Leitura do feed GTFS da SPTrans (formato por frequência).

O feed traz uma viagem-modelo por rota e sentido; o tempo de espera é derivado
do intervalo (headway), então todo tempo aqui é média, nunca horário exato.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

from app.services.distancias import acumular

MODAIS = {"1": "metro", "2": "trem", "3": "onibus"}
OBRIGATORIOS = ["agency", "stops", "routes", "trips", "stop_times", "calendar"]


@dataclass
class Feed:
    stops: dict[str, dict] = field(default_factory=dict)
    routes: dict[str, dict] = field(default_factory=dict)
    trips: dict[str, dict] = field(default_factory=dict)
    # trip_id -> [(stop_id, segundos desde o início da viagem)]
    stop_times: dict[str, list[tuple[str, int]]] = field(default_factory=dict)
    # trip_id -> [(início_s, fim_s, headway_s)]
    frequencies: dict[str, list[tuple[int, int, int]]] = field(default_factory=dict)
    # trip_id -> metros acumulados em cada parada (só metrô e trem)
    distancias: dict[str, list[float]] = field(default_factory=dict)


def _segundos(hhmmss: str) -> int:
    h, m, s = hhmmss.split(":")
    return int(h) * 3600 + int(m) * 60 + int(s)


def _ler(pasta: Path, nome: str):
    with open(pasta / f"{nome}.txt", encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def carregar(pasta: Path) -> Feed:
    faltando = [n for n in OBRIGATORIOS if not (pasta / f"{n}.txt").exists()]
    if faltando:
        raise FileNotFoundError(f"GTFS incompleto, faltam: {', '.join(faltando)}")

    feed = Feed()
    for r in _ler(pasta, "stops"):
        feed.stops[r["stop_id"]] = {
            "id": r["stop_id"],
            "nome": r["stop_name"],
            "lat": float(r["stop_lat"]),
            "lon": float(r["stop_lon"]),
        }
    for r in _ler(pasta, "routes"):
        feed.routes[r["route_id"]] = {
            "id": r["route_id"],
            "curto": r["route_short_name"],
            "longo": r["route_long_name"],
            "modal": MODAIS.get(r["route_type"], "outro"),
        }
    for r in _ler(pasta, "trips"):
        feed.trips[r["trip_id"]] = {
            "id": r["trip_id"],
            "rota": r["route_id"],
            "sentido": r["trip_headsign"],
            "direcao": r["direction_id"],
            "shape": r.get("shape_id", ""),
        }

    brutos: dict[str, list[tuple[int, str, int]]] = {}
    for r in _ler(pasta, "stop_times"):
        brutos.setdefault(r["trip_id"], []).append(
            (int(r["stop_sequence"]), r["stop_id"], _segundos(r["arrival_time"]))
        )
    for trip_id, itens in brutos.items():
        itens.sort()
        t0 = itens[0][2]
        feed.stop_times[trip_id] = [(sid, t - t0) for _, sid, t in itens]

    if (pasta / "frequencies.txt").exists():
        for r in _ler(pasta, "frequencies"):
            feed.frequencies.setdefault(r["trip_id"], []).append(
                (_segundos(r["start_time"]), _segundos(r["end_time"]), int(r["headway_secs"]))
            )
    _calcular_distancias(feed, pasta)
    return feed


def _calcular_distancias(feed: Feed, pasta: Path) -> None:
    """Preenche feed.distancias para metrô e trem. Ônibus mantêm o tempo do feed."""
    trilhos = {
        tid: t
        for tid, t in feed.trips.items()
        if feed.routes[t["rota"]]["modal"] != "onibus" and tid in feed.stop_times
    }
    usados = {t["shape"] for t in trilhos.values()}
    pontos: dict[str, list[tuple[int, float, float, float]]] = {}
    if (pasta / "shapes.txt").exists():
        for r in _ler(pasta, "shapes"):
            if r["shape_id"] in usados and r.get("shape_dist_traveled"):
                pontos.setdefault(r["shape_id"], []).append(
                    (
                        int(r["shape_pt_sequence"]),
                        float(r["shape_pt_lat"]),
                        float(r["shape_pt_lon"]),
                        float(r["shape_dist_traveled"]),
                    )
                )
    tracados = {sid: [p[1:] for p in sorted(ps)] for sid, ps in pontos.items()}

    for tid, t in trilhos.items():
        paradas = [(feed.stops[s]["lat"], feed.stops[s]["lon"]) for s, _ in feed.stop_times[tid]]
        feed.distancias[tid] = acumular(paradas, tracados.get(t["shape"], []))


def validar(feed: Feed) -> dict:
    """Checagens de integridade. Devolve contagens e a lista de erros."""
    erros = []
    por_modal: dict[str, int] = {}
    for r in feed.routes.values():
        por_modal[r["modal"]] = por_modal.get(r["modal"], 0) + 1
    for tid, t in feed.trips.items():
        if t["rota"] not in feed.routes:
            erros.append(f"viagem {tid} aponta para rota inexistente {t['rota']}")
        if tid not in feed.stop_times:
            erros.append(f"viagem {tid} sem stop_times")
    for tid, itens in feed.stop_times.items():
        for sid, _ in itens:
            if sid not in feed.stops:
                erros.append(f"stop_id {sid} (viagem {tid}) ausente em stops")
                break
    return {
        "paradas": len(feed.stops),
        "rotas": len(feed.routes),
        "viagens": len(feed.trips),
        "por_modal": por_modal,
        "erros": erros,
    }
