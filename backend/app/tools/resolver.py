"""Do que a pessoa escreveu até uma estação que existe.

Ordem: nome ou apelido exato -> nome ambíguo (perguntar) -> nomes parecidos (perguntar).
Nunca escolhe sozinho quando há dúvida.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from difflib import get_close_matches

from app.services.grafo import Rede, achar_estacao, simplificar


@dataclass
class Resolucao:
    nome: str | None = None
    opcoes: list[str] = field(default_factory=list)  # preenchido quando é preciso perguntar


def resolver(rede: Rede, texto: str) -> Resolucao:
    achada = achar_estacao(rede, texto)
    if achada:
        return Resolucao(nome=achada[0])
    chave = simplificar(texto)
    if chave in rede.ambiguos:
        return Resolucao(opcoes=rede.ambiguos[chave])
    indice = {simplificar(k): rede.nomes_oficiais[k] for k in rede.estacoes}
    parecidas = get_close_matches(chave, indice, n=3, cutoff=0.8)
    return Resolucao(opcoes=list(dict.fromkeys(indice[p] for p in parecidas)))
