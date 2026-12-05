"""Avaliação por regras, sem IA julgando: compara cada resposta com o gabarito do cenário."""

from __future__ import annotations

import json
from pathlib import Path

from app.evaluation.validador import validar_trajeto
from app.schemas.conversa import RespostaConversa
from app.services.grafo import Rede, normalizar

CENARIOS = Path(__file__).resolve().parents[3] / "datasets" / "avaliacao" / "cenarios.jsonl"

CATEGORIAS_OBRIGATORIAS = {
    "trajeto simples",
    "com baldeação",
    "multimodal",
    "origem ou destino ambíguo",
    "estação inexistente",
    "informação insuficiente",
    "pergunta de continuação",
    "falha na fonte de dados",
    "fora da cobertura geográfica",
    "ônibus sem cobertura",
}


def carregar_cenarios(caminho: Path = CENARIOS) -> list[dict]:
    texto = caminho.read_text(encoding="utf-8")
    return [json.loads(linha) for linha in texto.splitlines() if linha.strip()]


def conferir(resposta: RespostaConversa, esperado: dict, rede: Rede) -> list[str]:
    """Lista de falhas; vazia quando a resposta bate com o gabarito."""
    falhas = []
    if resposta.situacao != esperado["situacao"]:
        falhas.append(f"situação {resposta.situacao}, esperada {esperado['situacao']}")
    t = resposta.trajeto
    if "linhas" in esperado:
        if t is None:
            return [*falhas, "não trouxe trajeto"]
        for campo in ("origem", "destino"):
            if campo in esperado and getattr(t, campo) != esperado[campo]:
                falhas.append(f"{campo} {getattr(t, campo)}, esperado {esperado[campo]}")
        linhas = [e.rota for e in t.etapas]
        if linhas != esperado["linhas"]:
            falhas.append(f"linhas {linhas}, esperadas {esperado['linhas']}")
        valor = t.tarifa.valor_brl if t.tarifa else None
        if "tarifa" in esperado and valor != esperado["tarifa"]:
            falhas.append(f"tarifa {valor}, esperada {esperado['tarifa']}")
        falhas += [f"trajeto reprovado: {p}" for p in validar_trajeto(rede, t)]
    elif t is not None:
        falhas.append("trouxe um trajeto quando não deveria")
    texto = normalizar(resposta.resposta)
    falhas += [f'faltou "{x}"' for x in esperado.get("contem", []) if normalizar(x) not in texto]
    falhas += [f'disse "{x}"' for x in esperado.get("nao_contem", []) if normalizar(x) in texto]
    return falhas
