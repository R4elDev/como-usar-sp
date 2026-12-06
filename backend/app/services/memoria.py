"""Memória da conversa que viaja com o navegador, para servidores que não guardam estado.

O pacote é assinado: a pessoa pode guardá-lo e devolvê-lo, mas não alterá-lo. Isso importa porque
as falas anteriores do assistente servem de fonte na conferência. Não é cifrado: o conteúdo é a
própria conversa dela.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import zlib

CAMPOS = ("historico", "origem", "destino", "perfil", "nota_origem", "nota_destino")
LIMITE = 40_000
_LIMITE_ABERTO = 200_000


def _assinar(corpo: str, chave: bytes) -> str:
    return hmac.new(chave, corpo.encode(), hashlib.sha256).hexdigest()


def selar(conversa_id: str, estado: dict, chave: bytes) -> str | None:
    # campo vazio fica de fora: devolvê-lo como None quebraria o estado (perfil é obrigatório)
    dados = {c: estado[c] for c in CAMPOS if estado.get(c) is not None}
    dados["historico"] = [t.model_dump() for t in dados.get("historico", [])]
    texto = json.dumps({"id": conversa_id, **dados}, ensure_ascii=False)
    corpo = base64.urlsafe_b64encode(zlib.compress(texto.encode())).decode()
    pacote = f"{corpo}.{_assinar(corpo, chave)}"
    return pacote if len(pacote) <= LIMITE else None


def abrir(pacote: str | None, conversa_id: str, chave: bytes) -> dict:
    """Campos para repor no estado; vazio se faltar, for de outra conversa ou tiver sido mexido."""
    corpo, _, assinatura = (pacote or "").partition(".")
    if not corpo or not hmac.compare_digest(assinatura.encode(), _assinar(corpo, chave).encode()):
        return {}
    try:
        solto = zlib.decompressobj().decompress(base64.urlsafe_b64decode(corpo), _LIMITE_ABERTO)
        dados = json.loads(solto)
    except (ValueError, zlib.error):
        return {}
    if dados.get("id") != conversa_id:
        return {}
    return {c: dados[c] for c in CAMPOS if dados.get(c) is not None}
