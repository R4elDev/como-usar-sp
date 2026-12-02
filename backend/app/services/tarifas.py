"""Cálculo determinístico de tarifa (ADR-006). A LLM nunca calcula; só explica o resultado.

Regra de ouro: se não dá para confirmar o total, `valor_brl` é None e a observação diz por quê.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path

from app.services.grafo import normalizar
from app.services.rotas import Trajeto

PERFIS = ("comum", "vale_transporte", "estudante")
TRILHOS = ("metro", "trem")


@dataclass
class Tarifa:
    perfil: str
    valor_brl: float | None
    valor_minimo_brl: float | None
    vigente_desde: str
    verificado_em: str
    fonte_url: str
    observacoes: list[str] = field(default_factory=list)


def carregar_tabela(caminho: Path) -> dict:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def calcular(trajeto: Trajeto, tabela: dict, perfil: str = "comum") -> Tarifa:
    if perfil not in PERFIS:
        raise ValueError(f"perfil desconhecido: {perfil}")
    precos = tabela["perfis"][perfil]
    etapas = trajeto.etapas
    onibus = sum(e.modal == "onibus" for e in etapas)
    usa_trilhos = any(e.modal in TRILHOS for e in etapas)
    tipo = "integrada" if onibus and usa_trilhos else "onibus" if onibus else "trilhos"
    regra = precos[tipo]
    obs: list[str] = []
    problemas: list[str] = []

    if onibus and onibus > regra["embarques_onibus"]:
        problemas.append(
            f"O trajeto usa {onibus} ônibus e esta tarifa cobre {regra['embarques_onibus']}."
        )
    if "janela_horas" in regra and trajeto.minutos_total > regra["janela_horas"] * 60:
        problemas.append(f"O trajeto passa da janela de {regra['janela_horas']} horas.")
    if tipo == "integrada":
        problemas += _conferir_integracao(trajeto, regra)

    for antes, depois in pairwise(etapas):
        if antes.modal in TRILHOS and depois.modal in TRILHOS:
            achada = _transferencia(tabela, antes.desembarque, depois.embarque)
            if achada is None:
                problemas.append(
                    f"Não confirmei se a troca em {antes.desembarque} é sem nova cobrança."
                )
            elif achada["condicao"] and _entre_operadores(antes.modal, depois.modal):
                obs.append(f"{antes.desembarque}: {achada['condicao']}")

    if any(e.rota.endswith(("17A", "17W")) for e in etapas):
        problemas.append("Não confirmei a cobrança na Linha 17-Ouro.")
    if onibus:
        obs.append(
            "Aos domingos e em 25/12, 1º/1 e 25/1 os ônibus municipais não cobram tarifa."
        )

    valor = regra["valor_brl"]
    return Tarifa(
        perfil=perfil,
        valor_brl=None if problemas else valor,
        valor_minimo_brl=valor if problemas else None,
        vigente_desde=tabela["vigente_desde"],
        verificado_em=tabela["verificado_em"],
        fonte_url=tabela["fonte_url"],
        observacoes=problemas + obs,
    )


def _entre_operadores(a: str, b: str) -> bool:
    return {a, b} == {"metro", "trem"}


def _transferencia(tabela: dict, desembarque: str, embarque: str) -> dict | None:
    par = {normalizar(desembarque), normalizar(embarque)}
    for item in tabela["transferencias_entre_trilhos"]["estacoes"]:
        if par <= {normalizar(n) for n in item["nomes"]}:
            return item
    return None


def _conferir_integracao(trajeto: Trajeto, regra: dict) -> list[str]:
    modais = [e.modal in TRILHOS for e in trajeto.etapas]
    # cada passagem de ônibus para trilho é uma entrada no sistema metroferroviário
    entradas = sum(m and (i == 0 or not modais[i - 1]) for i, m in enumerate(modais))
    if entradas > 1:
        return ["A integração cobre uma única entrada no Metrô/trem."]
    antes = sum(
        e.minutos_viagem + e.minutos_espera for e in trajeto.etapas[: modais.index(True)]
    )
    if antes > regra["entrada_nos_trilhos_ate_horas"] * 60:
        return ["A entrada no Metrô/trem passa do prazo da integração."]
    return []
