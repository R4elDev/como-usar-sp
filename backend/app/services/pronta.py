"""A rede já montada, guardada em arquivo para o servidor subir rápido.

O arquivo é gerado por `montar_publicacao.py` a partir do GTFS e não vai para o Git. Pickle só é
seguro porque o arquivo é nosso: nunca carregue um recebido de fora.
"""

from __future__ import annotations

import pickle
from pathlib import Path

from app.services.grafo import Rede, carregar_curado, construir_rede
from app.services.gtfs import carregar


def montar(gtfs: Path, curado: Path) -> Rede:
    return construir_rede(carregar(gtfs), carregar_curado(curado))


def guardar(rede: Rede, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(pickle.dumps(rede, protocol=5))


def obter(pronta: Path | None, gtfs: Path, curado: Path) -> Rede | None:
    """O arquivo pronto, se configurado; senão monta do GTFS; sem nenhum, None."""
    if pronta and pronta.exists():
        return pickle.loads(pronta.read_bytes())
    return montar(gtfs, curado) if gtfs.exists() else None
