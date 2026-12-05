"""Testa o juiz em casos de resposta conhecida, antes de confiar nas notas dele. Tem custo.

    uv run python calibrar.py ajuste     # casos que podem orientar mudanças na rubrica
    uv run python calibrar.py reserva    # casos guardados, para conferir depois
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime

from langchain_core.callbacks import get_usage_metadata_callback

from app.agents.modelos import criar_bedrock
from app.agents.prompts import VERSAO_JUDGE
from app.config import Configuracao
from app.evaluation.judge import (
    CRITERIOS,
    MAXIMO_DE_ALARMES_FALSOS,
    MAXIMO_DE_ERROS_PERDIDOS,
    concorda,
    julgar,
)
from app.main import RAIZ
from app.observabilidade import criar_rastreio

CASOS = RAIZ / "datasets" / "avaliacao" / "calibracao.jsonl"


def carregar_casos(grupo: str | None = None) -> list[dict]:
    casos = [json.loads(x) for x in CASOS.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [c for c in casos if grupo in (None, c["grupo"])]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argparse.ArgumentParser(description="Calibração do juiz")
    args.add_argument("grupo", choices=["ajuste", "reserva"])
    grupo = args.parse_args().grupo
    cfg = Configuracao()
    cliente, rastreio = criar_rastreio(cfg)
    config = {"callbacks": [rastreio]} if rastreio else None
    llm = criar_bedrock(cfg)
    linhas, perdidos, alarmes = [], 0, 0
    with get_usage_metadata_callback() as uso:
        for caso in carregar_casos(grupo):
            v = julgar(llm, caso["pergunta"], caso["dados"], caso["resposta"], config)
            certo = concorda(caso, v)
            perdidos += bool(caso["reprovar_em"]) and not certo
            alarmes += not caso["reprovar_em"] and not certo
            notas = " | ".join(str(getattr(v, c)) for c in CRITERIOS)
            esperado = caso["erro_plantado"] or "resposta boa"
            linhas.append(
                f"| {caso['id']} | {esperado} | {notas} | {'sim' if certo else '**não**'} | "
                f"{v.motivo.replace('|', '/')} |"
            )
    if cliente:
        cliente.flush()
    tokens = next(iter(uso.usage_metadata.values()), {})
    passou = perdidos <= MAXIMO_DE_ERROS_PERDIDOS and alarmes <= MAXIMO_DE_ALARMES_FALSOS
    texto = "\n".join(
        [
            f"## Calibração do juiz — grupo {grupo} — {datetime.now():%d/%m/%Y %H:%M}",
            "",
            f"- Modelo: `{cfg.bedrock_model_id}` (o mesmo que escreve as respostas); `{VERSAO_JUDGE}`",
            (f"- Meta: erros perdidos <= {MAXIMO_DE_ERROS_PERDIDOS}; alarmes falsos <= "
            f"{MAXIMO_DE_ALARMES_FALSOS}"),
            (f"- Resultado: {perdidos} erro(s) perdido(s), {alarmes} alarme(s) falso(s): "
            f"**{'passou' if passou else 'não passou'}**"),
            (f"- Tokens: {tokens.get('input_tokens', 0)} de entrada, "
            f"{tokens.get('output_tokens', 0)} de saída"),
            "",
            ("| Caso | Erro plantado | Clareza | Relevância | Completude | Fundamentação | "
            "Iniciante | Concordou | Motivo do juiz |"),
            "|---|---|---|---|---|---|---|---|---|",
            *linhas,
            "",
        ]
    )
    destino = RAIZ / "docs" / "avaliacoes" / f"{datetime.now():%Y-%m-%d}-calibracao-judge.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    anterior = destino.read_text(encoding="utf-8") + "\n" if destino.exists() else ""
    destino.write_text(anterior + texto, encoding="utf-8")
    print(texto)
    return 0 if passou else 1


if __name__ == "__main__":
    raise SystemExit(main())
