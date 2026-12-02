"""Contrato das consultas de linhas e estações."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

Modal = Literal["metro", "trem", "onibus"]


class Linha(BaseModel):
    linha: str
    modal: Modal
    nome: str
    sentidos: list[str]


class EstacoesDaLinha(BaseModel):
    linha: str
    modal: Modal
    sentido: str
    estacoes: list[str]


class Ligacao(BaseModel):
    estacao: str
    minutos: float
    fonte: str


class Estacao(BaseModel):
    nome: str
    linhas: list[str]
    ligacoes: list[Ligacao]
