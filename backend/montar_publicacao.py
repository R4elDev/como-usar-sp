"""Monta a pasta que vai para a Vercel: código, tarifas e a rede pronta. Nada é enviado aqui.

    uv run python montar_publicacao.py

A pasta fica em datasets/processed/vercel-api (fora do Git). A rede pronta deriva do GTFS.
"""

import shutil

from app.main import CURADO, GTFS_DIR, RAIZ
from app.services.pronta import guardar, montar

DESTINO = RAIZ / "datasets" / "processed" / "vercel-api"
BACKEND = RAIZ / "backend"


def publicar() -> None:
    # a ligação com o projeto da Vercel (.vercel) sobrevive à remontagem
    for velho in ("app", "dados"):
        shutil.rmtree(DESTINO / velho, ignore_errors=True)
    shutil.copytree(BACKEND / "app", DESTINO / "app", ignore=shutil.ignore_patterns("__pycache__"))
    for nome in ("pyproject.toml", "uv.lock"):
        shutil.copy(BACKEND / nome, DESTINO / nome)
    guardar(montar(GTFS_DIR, CURADO), DESTINO / "dados" / "rede.pkl")
    shutil.copy(RAIZ / "datasets" / "tarifas.json", DESTINO / "dados" / "tarifas.json")


if __name__ == "__main__":
    publicar()
    total = sum(f.stat().st_size for f in DESTINO.rglob("*") if f.is_file())
    print(f"{DESTINO} ({total / 1e6:.1f} MB)")
