"""Testa o juiz da conversa em falas de veredito conhecido. Tem custo.

    uv run python calibrar_conversa.py ajuste     # casos que podem orientar a rubrica
    uv run python calibrar_conversa.py reserva    # casos guardados, para conferir depois
"""

from __future__ import annotations

import argparse
import json
import sys
import time

from app.agents.modelos import criar_bedrock
from app.agents.prompts import VERSAO_JUDGE_CONVERSA
from app.config import Configuracao
from app.evaluation.judge import julgar_conversa
from app.main import RAIZ

CASOS = RAIZ / "datasets" / "avaliacao" / "calibracao_conversa.jsonl"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argparse.ArgumentParser(description="Calibração do juiz da conversa")
    args.add_argument("grupo", choices=["ajuste", "reserva"])
    grupo = args.parse_args().grupo
    llm = criar_bedrock(Configuracao())
    casos = [json.loads(x) for x in CASOS.read_text(encoding="utf-8").splitlines() if x.strip()]
    perdidos = alarmes = 0
    print(f"{VERSAO_JUDGE_CONVERSA}, grupo {grupo}")
    for c in (c for c in casos if c["grupo"] == grupo):
        inicio = time.perf_counter()
        v = julgar_conversa(llm, c["pergunta"], c["anterior"], c["fontes"], c["resposta"])
        certo = v.aprovada == c["aprovada"]
        perdidos += not certo and not c["aprovada"]
        alarmes += not certo and c["aprovada"]
        print(f"| {c['id']} | esperado {'aprovar' if c['aprovada'] else 'reprovar'} | "
              f"{'ok' if certo else 'ERROU'} | {time.perf_counter() - inicio:.1f}s | {v.motivo} |")
    print(f"erros perdidos: {perdidos}; alarmes falsos: {alarmes}")
    return 1 if perdidos or alarmes > 1 else 0


if __name__ == "__main__":
    raise SystemExit(main())
