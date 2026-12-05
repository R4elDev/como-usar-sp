"""Lugares que não são estação: onde ficam (OpenStreetMap) e qual estação está mais perto.

O texto do lugar é enviado ao serviço público Nominatim, que pede no máximo uma busca por segundo,
identificação do programa e crédito aos colaboradores do OpenStreetMap. Nada aqui é palpite da IA.
"""

from __future__ import annotations

import json
import logging
import math
import re
import threading
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass

from app.services.grafo import Rede, normalizar

log = logging.getLogger(__name__)

ENDERECO = "https://nominatim.openstreetmap.org/search"
PROGRAMA = "transit-prototype/0.1"
GRANDE_SP = "-47.20,-23.10,-46.10,-24.00"  # oeste, norte, leste, sul
INTERVALO_S = 1.1
TEMPO_LIMITE_S = 6
LONGE_DEMAIS_M = 3000
CREDITO = "© colaboradores do OpenStreetMap"


class MapaIndisponivel(Exception):
    pass


@dataclass(frozen=True)
class Lugar:
    nome: str
    endereco: str
    lat: float
    lon: float


Buscador = Callable[[str], "Lugar | None"]


def _formatar(achado: dict) -> Lugar:
    e = achado.get("address") or {}
    nome = achado.get("name") or achado["display_name"].split(",")[0]
    rua = " ".join(x for x in (e.get("road"), e.get("house_number")) if x)
    bairro = e.get("suburb") or e.get("neighbourhood") or e.get("city_district")
    cidade = e.get("city") or e.get("town") or e.get("municipality")
    partes = [p for p in (rua, bairro, cidade) if p and p != nome]
    return Lugar(nome, ", ".join(partes), float(achado["lat"]), float(achado["lon"]))


_SEM_PESO = {"o", "a", "os", "as", "de", "do", "da", "dos", "das", "no", "na", "em", "sp", "sao", "paulo"}


def combina(procurado: str, achado: dict) -> bool:
    """O mapa devolve o que for parecido: "mec 1000" já trouxe uma "Praça MEC"."""
    nomes = " ".join(
        [achado.get("display_name", ""), *(achado.get("namedetails") or {}).values()]
    )
    tem = set(re.findall(r"\w+", normalizar(nomes)))
    return all(p in tem for p in re.findall(r"\w+", normalizar(procurado)) if p not in _SEM_PESO)


class Nominatim:
    def __init__(self, abrir=urllib.request.urlopen):
        self._abrir = abrir
        self._vez = threading.Lock()
        self._ultima = 0.0
        self._guardados: dict[str, Lugar | None] = {}

    def __call__(self, texto: str) -> Lugar | None:
        chave = " ".join(texto.lower().split())[:120]
        if not chave:
            return None
        with self._vez:
            if chave in self._guardados:
                return self._guardados[chave]
            espera = INTERVALO_S - (time.monotonic() - self._ultima)
            if espera > 0:
                time.sleep(espera)
            consulta = urllib.parse.urlencode(
                {"q": chave, "format": "jsonv2", "limit": 3, "countrycodes": "br",
                 "viewbox": GRANDE_SP, "bounded": 1, "addressdetails": 1, "namedetails": 1}
            )
            pedido = urllib.request.Request(
                f"{ENDERECO}?{consulta}",
                headers={"User-Agent": PROGRAMA, "Accept-Language": "pt-BR"},
            )
            try:
                with self._abrir(pedido, timeout=TEMPO_LIMITE_S) as resposta:
                    achados = json.load(resposta)
                certos = (x for x in achados if combina(chave, x))
                lugar = next((_formatar(x) for x in certos), None)
            except Exception as erro:
                log.warning("mapa indisponível: %s", type(erro).__name__)
                raise MapaIndisponivel from erro
            finally:
                self._ultima = time.monotonic()
            if len(self._guardados) < 500:
                self._guardados[chave] = lugar
            return lugar


def metros(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distância em linha reta, boa o bastante para escala de cidade."""
    x = math.radians(lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot(x, math.radians(lat2 - lat1)) * 6_371_000


def estacao_mais_proxima(rede: Rede, lugar: Lugar) -> tuple[str, float]:
    return min(
        (
            (rede.nomes_oficiais[chave], metros(lugar.lat, lugar.lon, p["lat"], p["lon"]))
            for chave, ids in rede.estacoes.items()
            for p in (rede.feed.stops[i] for i in ids)
        ),
        key=lambda par: par[1],
    )


def distancia_legivel(m: float) -> str:
    return f"{round(m, -1):.0f} m" if m < 1000 else f"{m / 1000:.1f} km".replace(".", ",")


def explicar(lugar: Lugar, estacao: str, m: float) -> str:
    onde = f" ({lugar.endereco})" if lugar.endereco else ""
    return (
        f"Achei {lugar.nome}{onde} no OpenStreetMap. A estação mais próxima desse lugar é "
        f"{estacao}, a cerca de {distancia_legivel(m)} dele em linha reta."
    )
