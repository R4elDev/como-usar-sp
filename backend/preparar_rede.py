"""Gera o arquivo da rede pronta para a hospedagem.

    uv run python preparar_rede.py
"""

from app.main import CURADO, GTFS_DIR, RAIZ
from app.services.pronta import guardar, montar

DESTINO = RAIZ / "datasets" / "processed" / "rede.pkl"

if __name__ == "__main__":
    guardar(montar(GTFS_DIR, CURADO), DESTINO)
    print(f"{DESTINO} ({DESTINO.stat().st_size / 1e6:.1f} MB)")
