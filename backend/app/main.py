import json
import os
from contextlib import asynccontextmanager
from hmac import compare_digest
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, StreamingResponse

from app.agents.modelos import criar_bedrock
from app.config import Configuracao
from app.observabilidade import criar_rastreio
from app.schemas.conversa import PedidoConversa, RespostaConversa
from app.schemas.rede import Estacao, EstacoesDaLinha, Linha, Modal
from app.schemas.trajeto import (
    MesmaEstacao,
    NaoEncontrado,
    NomeDeEstacao,
    Perfil,
    RespostaTrajeto,
    Saude,
    Tarifa,
    TrajetoEncontrado,
)
from app.services.conversa import Assistente
from app.services.credenciais import CABECALHO, token
from app.services.grafo import Rede
from app.services.pronta import obter
from app.services.rotas import planejar
from app.services.tarifas import calcular, carregar_tabela
from app.tools.estacoes import (
    TRILHOS,
    consultar_estacao,
    estacoes_da_linha,
    listar_linhas,
    motivo_sem_trajeto,
)
from app.tools.lugares import Nominatim

RAIZ = Path(__file__).resolve().parents[2]
PACOTE = Path(__file__).resolve().parents[1] / "dados"  # só existe no pacote de publicação
GTFS_DIR = Path(os.getenv("GTFS_DIR", RAIZ / "datasets" / "raw" / "_sptrans_gtfs"))
CURADO = Path(os.getenv("CURADO_PATH", RAIZ / "datasets" / "curado" / "transporte.json"))
TARIFAS = carregar_tabela(
    Path(
        os.getenv(
            "TARIFAS_PATH",
            PACOTE / "tarifas.json" if PACOTE.exists() else RAIZ / "datasets" / "tarifas.json",
        )
    )
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Monta o grafo uma vez, na subida. Sem o feed, a API sobe mas /trajeto responde 503.
    pronta = os.getenv("REDE_PRONTA") or (PACOTE / "rede.pkl" if PACOTE.exists() else None)
    app.state.rede = obter(Path(pronta) if pronta else None, GTFS_DIR, CURADO)
    app.state.assistente = None
    cfg = Configuracao()
    cliente, rastreio = criar_rastreio(cfg)
    if app.state.rede and cfg.tem_bedrock:
        segredo = cfg.segredo_memoria
        app.state.assistente = Assistente(
            criar_bedrock(cfg),
            app.state.rede,
            TARIFAS,
            rastreio,
            cliente,
            lugares=Nominatim(),
            segredo=segredo.get_secret_value().encode() if segredo else None,
        )
    yield
    if cliente:
        cliente.flush()


app = FastAPI(title="Como Usar SP", version="0.1.0", lifespan=lifespan)


@app.middleware("http")
async def so_o_site(pedido: Request, seguir):
    """Publicada, a API só atende quem traz a chave do site; /health fica aberto."""
    chave = os.getenv("CHAVE_DA_API")
    trazida = pedido.headers.get("x-chave-da-api", "")
    if chave and pedido.url.path != "/health" and not compare_digest(trazida.encode(), chave.encode()):
        return JSONResponse({"detail": "Acesso não autorizado."}, status_code=401)
    return await seguir(pedido)


@app.middleware("http")
async def identidade_da_hospedagem(pedido: Request, seguir):
    token.guardar(pedido.headers.get(CABECALHO))
    return await seguir(pedido)


@app.get("/health")
def health() -> Saude:
    return Saude()


def _rede() -> Rede:
    rede = getattr(app.state, "rede", None)
    if rede is None:
        raise HTTPException(503, "Dados de transporte indisponíveis no momento.")
    return rede


@app.get("/linhas")
def linhas(modal: Modal | None = None) -> list[Linha]:
    """Sem filtro, devolve metrô e trem (ônibus são mais de mil)."""
    return listar_linhas(_rede(), (modal,) if modal else TRILHOS)


@app.get("/linhas/{linha}/estacoes", responses={404: {"description": "Linha desconhecida"}})
def linha_estacoes(linha: str) -> EstacoesDaLinha:
    achada = estacoes_da_linha(_rede(), linha)
    if achada is None:
        raise HTTPException(404, "Não conheço essa linha de metrô ou trem.")
    return achada


@app.get("/estacoes/{nome}", responses={404: {"description": "Estação desconhecida"}})
def estacao(nome: str) -> Estacao:
    achada = consultar_estacao(_rede(), nome)
    if achada is None:
        raise HTTPException(404, f'Não encontrei "{nome}" entre as estações de metrô e trem.')
    return achada


@app.get(
    "/trajeto",
    response_model=RespostaTrajeto,
    responses={503: {"description": "Dados de transporte indisponíveis"}},
)
def trajeto(
    origem: Annotated[NomeDeEstacao, Query(description="Estação de metrô ou trem")],
    destino: Annotated[NomeDeEstacao, Query(description="Estação de metrô ou trem")],
    perfil: Perfil = "comum",
) -> TrajetoEncontrado | MesmaEstacao | NaoEncontrado:
    rede = _rede()
    t = planejar(rede, origem, destino)
    if t is None:
        return NaoEncontrado(motivo=motivo_sem_trajeto(rede, origem, destino))
    if not t.etapas:
        return MesmaEstacao(motivo=f"Origem e destino são a mesma estação: {t.origem}.")
    resposta = TrajetoEncontrado.model_validate(t)
    resposta.tarifa = Tarifa.model_validate(calcular(t, TARIFAS, perfil))
    return resposta


def _assistente() -> Assistente:
    assistente = getattr(app.state, "assistente", None)
    if assistente is None:
        raise HTTPException(503, "A conversa está indisponível: IA ou dados não configurados.")
    return assistente


@app.post("/conversa", responses={503: {"description": "IA ou dados indisponíveis"}})
def conversa(pedido: PedidoConversa) -> RespostaConversa:
    return _assistente().perguntar(pedido.mensagem, pedido.conversa_id, pedido.memoria)


@app.post(
    "/conversa/stream",
    response_class=StreamingResponse,
    responses={
        200: {"content": {"text/event-stream": {}}},
        503: {"description": "IA ou dados indisponíveis"},
    },
)
def conversa_em_partes(pedido: PedidoConversa) -> StreamingResponse:
    """A mesma conversa por Server-Sent Events (ADR-009 e ADR-016)."""
    eventos = _assistente().transmitir(pedido.mensagem, pedido.conversa_id, pedido.memoria)
    return StreamingResponse(
        (f"event: {tipo}\ndata: {json.dumps(dados, ensure_ascii=False)}\n\n" for tipo, dados in eventos),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
