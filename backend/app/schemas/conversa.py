"""Contratos da conversa: o que a IA pode devolver e o estado que percorre o grafo."""

from __future__ import annotations

from typing import Annotated, Literal

from langchain_core.messages import AnyMessage
from pydantic import BaseModel, Field, StringConstraints

from app.schemas.trajeto import Perfil, TrajetoEncontrado

Mensagem = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
Situacao = Literal["respondido", "precisa_info", "nao_sei", "erro"]


class Intencao(BaseModel):
    """Pedido esperado em um cenário de avaliação (usado pelo gabarito e pela LLM simulada)."""

    tipo: Literal["trajeto", "estacao", "linha", "status", "fora_do_escopo"]
    origem: str | None = Field(default=None, max_length=100)
    destino: str | None = Field(default=None, max_length=100)
    estacao: str | None = Field(default=None, max_length=100)
    linha: str | None = Field(default=None, max_length=40)
    perfil: Perfil | None = None
    inverter: bool = False


class Turno(BaseModel):
    autor: Literal["pessoa", "assistente"]
    texto: str


class Estado(BaseModel):
    """Estado do grafo. Os campos de memória sobrevivem entre as mensagens da mesma conversa;
    os demais são zerados a cada nova mensagem."""

    mensagem: str = ""

    # memória da conversa
    historico: list[Turno] = Field(default_factory=list)
    origem: str | None = None
    destino: str | None = None
    perfil: Perfil = "comum"
    # quando a origem ou o destino veio de um lugar, o que foi achado no mapa
    nota_origem: str | None = None
    nota_destino: str | None = None

    # desta mensagem
    passos: list[AnyMessage] = Field(default_factory=list)  # chamadas de ferramenta e retornos
    proximo: Literal["ferramentas", "conversar", "planejar", "responder"] = "responder"
    trajeto: TrajetoEncontrado | None = None
    informacao: str | None = None
    problemas: list[str] = Field(default_factory=list)
    aviso_interno: str | None = None  # por que caímos num texto pronto, se caímos
    resposta: str = ""
    situacao: Situacao = "respondido"


class PedidoConversa(BaseModel):
    mensagem: Mensagem
    conversa_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9-]{8,64}$")
    memoria: str | None = Field(default=None, max_length=40_000)  # devolvida pela resposta anterior


class RespostaConversa(BaseModel):
    conversa_id: str
    situacao: Situacao
    resposta: str
    trajeto: TrajetoEncontrado | None = None
    memoria: str | None = None
