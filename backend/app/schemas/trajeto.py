"""Contrato da API de trajetos: o que pode entrar e o que sai.

As dataclasses de services/ são o raciocínio interno; estes modelos são a promessa feita
a quem consome a API (o frontend e, no grafo de IA, os nós que usam o planejador).
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

NomeDeEstacao = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]

AVISO_TEMPOS = (
    "Tempos são estimativas: espera média pelo intervalo entre veículos e, em metrô e "
    "trem, viagem calculada pela distância. Não é horário exato."
)


class _DoDominio(BaseModel):
    # permite montar o schema lendo os atributos das dataclasses do planejador
    model_config = ConfigDict(from_attributes=True)


class Etapa(_DoDominio):
    rota: str
    modal: Literal["metro", "trem", "onibus"]
    sentido: str
    embarque: str
    desembarque: str
    paradas: int = Field(ge=0)
    minutos_viagem: float = Field(ge=0)
    minutos_espera: float = Field(ge=0)
    fonte_tempo: str = Field(description="De onde veio o tempo de viagem")


class Baldeacao(_DoDominio):
    estacao: str
    minutos: float = Field(ge=0, description="Caminhada entre as plataformas")
    fonte: str


Perfil = Literal["comum", "vale_transporte", "estudante"]


class Tarifa(_DoDominio):
    perfil: Perfil
    valor_brl: float | None = Field(description="None quando não dá para confirmar o total")
    valor_minimo_brl: float | None = None
    vigente_desde: str
    verificado_em: str
    fonte_url: str
    observacoes: list[str]


class TrajetoEncontrado(_DoDominio):
    situacao: Literal["trajeto"] = "trajeto"
    encontrado: Literal[True] = True
    origem: str
    destino: str
    etapas: list[Etapa] = Field(min_length=1)
    baldeacoes: list[Baldeacao]
    num_baldeacoes: int = Field(ge=0)
    minutos_total: float = Field(ge=0)
    aviso: str = AVISO_TEMPOS
    tarifa: Tarifa | None = None
    lugares: list[str] = Field(default_factory=list)  # origem ou destino achados no mapa


class MesmaEstacao(BaseModel):
    situacao: Literal["mesma_estacao"] = "mesma_estacao"
    encontrado: Literal[True] = True
    mesma_estacao: Literal[True] = True
    motivo: str


class NaoEncontrado(BaseModel):
    situacao: Literal["nao_encontrado"] = "nao_encontrado"
    encontrado: Literal[False] = False
    motivo: str = "Não conheço uma dessas estações ou não achei caminho entre elas."


RespostaTrajeto = Annotated[
    TrajetoEncontrado | MesmaEstacao | NaoEncontrado, Field(discriminator="situacao")
]


class Saude(BaseModel):
    status: Literal["ok"] = "ok"
