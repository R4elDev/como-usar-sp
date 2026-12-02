"""Distância ao longo do traçado (shapes.txt) até cada parada de metrô e trem.

Existe porque o feed declara o mesmo tempo para qualquer trecho em trilhos (ADR-012):
com a distância, o tempo passa a ser estimado por velocidade comercial.
"""

from __future__ import annotations

import math


def metros_em_linha_reta(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Distância de haversine entre dois pontos (lat, lon)."""
    lat1, lat2 = math.radians(a[0]), math.radians(b[0])
    x = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    )
    return 12_742_000 * math.asin(math.sqrt(x))


def acumular(
    paradas: list[tuple[float, float]], tracado: list[tuple[float, float, float]]
) -> list[float]:
    """Metros acumulados em cada parada.

    paradas: (lat, lon) na ordem da viagem.
    tracado: (lat, lon, metros acumulados) na ordem do percurso; pode ser vazio.
    O trilho nunca é mais curto que a linha reta entre duas paradas: sem traçado, ou
    quando ele diz menos que isso (há um salto de ~4 km no feed entre Brás e Tatuapé),
    vale a linha reta.
    """
    posicoes: list[float | None] = []
    inicio = 0
    for parada in paradas:
        if not tracado:
            posicoes.append(None)
            continue
        # ponto do traçado mais próximo da parada, sempre andando para a frente
        inicio = min(
            range(inicio, len(tracado)),
            key=lambda i: metros_em_linha_reta(parada, tracado[i][:2]),
        )
        posicoes.append(tracado[inicio][2])

    acumulado = [0.0]
    for i in range(1, len(paradas)):
        trecho = metros_em_linha_reta(paradas[i - 1], paradas[i])
        if posicoes[i] is not None:
            trecho = max(trecho, posicoes[i] - posicoes[i - 1])
        acumulado.append(acumulado[-1] + trecho)
    return acumulado
