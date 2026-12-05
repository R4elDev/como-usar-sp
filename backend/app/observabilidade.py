"""Langfuse: um trace por mensagem, uma sessão por conversa. Tudo passa pela máscara.

A máscara roda na exportação (mask_otel_spans), sobre os atributos finais de cada span. Se ela
falhar, o SDK descarta o lote: o trace some, mas nada sai sem máscara.

A máscara usa padrões de texto: cobre e-mail, telefone, CPF, CEP e logradouros. Ela NÃO
reconhece nomes de pessoas nem endereços escritos sem "rua", "avenida" etc.
"""

from __future__ import annotations

import json
import re
from typing import Any

from langfuse.types import MaskOtelSpansParams, MaskOtelSpansResult, OtelSpanPatch

from app.config import Configuracao

_PADROES = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"), "[cpf]"),
    (re.compile(r"(?<!\d)(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}(?!\d)"), "[telefone]"),
    (re.compile(r"\b\d{5}-\d{3}\b"), "[cep]"),
    (
        re.compile(
            r"\b(?:rua|r\.|avenida|av\.|av|alameda|al\.|travessa|estrada|rodovia)\s+"
            r"[^,.;?!\n\"{}]+(?:,\s*(?:n[ºo.]*\s*)?\d+\w*)?",
            re.IGNORECASE,
        ),
        "[endereço]",
    ),
]


def mascarar(texto: str) -> str:
    for padrao, troca in _PADROES:
        texto = padrao.sub(troca, texto)
    return texto


def mascarar_dados(*, data: Any, **_: Any) -> Any:
    if isinstance(data, str):
        return mascarar(data)
    if isinstance(data, dict):
        return {k: mascarar_dados(data=v) for k, v in data.items()}
    if isinstance(data, (list, tuple)):
        return [mascarar_dados(data=v) for v in data]
    if hasattr(data, "model_dump"):
        return mascarar_dados(data=data.model_dump(mode="json"))
    if data is None or isinstance(data, (bool, int, float)):
        return data
    return mascarar(str(data))  # tipo desconhecido: vira texto e é mascarado


# identificadores nossos (UUID): mascarar um por engano quebraria o agrupamento por conversa
_ATRIBUTOS_DE_ID = {"session.id", "langfuse.trace.metadata.langfuse_session_id"}


def _mascarar_atributo(valor: str) -> str:
    """Objetos viajam como JSON em texto, com acentos escapados: abre, mascara e fecha."""
    try:
        dados = json.loads(valor)
    except ValueError:
        return mascarar(valor)
    if not isinstance(dados, (dict, list, str)):
        return mascarar(valor)
    limpo = mascarar_dados(data=dados)
    return valor if limpo == dados else json.dumps(limpo, ensure_ascii=False)


def mascarar_spans(*, params: MaskOtelSpansParams) -> MaskOtelSpansResult:
    patches = {}
    for ident, span in params.spans.items():
        novos: dict[str, Any] = {}
        for chave, valor in span.attributes.items():
            if chave in _ATRIBUTOS_DE_ID:
                continue
            if isinstance(valor, str):
                limpo = _mascarar_atributo(valor)
            elif isinstance(valor, (list, tuple)):
                limpo = [_mascarar_atributo(v) if isinstance(v, str) else v for v in valor]
                valor = list(valor)
            else:
                continue
            if limpo != valor:
                novos[chave] = limpo
        if novos:
            patches[ident] = OtelSpanPatch(set_attributes=novos)
    return MaskOtelSpansResult(span_patches=patches)


def criar_rastreio(cfg: Configuracao):
    """(cliente, handler) do Langfuse, ou (None, None) sem chaves."""
    if not cfg.tem_langfuse:
        return None, None
    from langfuse import Langfuse
    from langfuse.langchain import CallbackHandler

    cliente = Langfuse(
        public_key=cfg.langfuse_public_key,
        secret_key=cfg.langfuse_secret_key.get_secret_value(),
        base_url=cfg.langfuse_host,
        mask_otel_spans=mascarar_spans,
    )
    return cliente, CallbackHandler(public_key=cfg.langfuse_public_key)
