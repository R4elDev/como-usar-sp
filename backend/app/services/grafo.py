"""Do feed GTFS ao grafo de rotas.

Dois tipos de nó:
  ("P", stop_id)            -> estar na calçada, na parada
  ("L", trip_id, posição)   -> estar DENTRO do veículo daquela viagem, naquela parada

Arestas:
  embarque     P -> L   custo = espera média (metade do intervalo entre veículos)
  viagem       L -> L   custo = tempo até a próxima parada
  desembarque  L -> P   custo = 0
  baldeação    P -> P   custo = caminhada (vem da camada curada)

Como a espera só é cobrada no embarque, ficar na mesma linha não paga espera de novo,
e trocar de linha paga. Todos os tempos são médias, nunca horário exato.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import networkx as nx

from app.services.gtfs import Feed

JANELA_INICIO, JANELA_FIM = 6 * 3600, 20 * 3600  # faixa usada para o intervalo médio
HEADWAY_PADRAO = 900  # 15 min, só quando a viagem não tem frequência no feed


def normalizar(texto: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"
    )
    return " ".join(sem_acento.split())


_PREFIXO = re.compile(
    r"^(?:(?:a|o|na|no) )?(?:(?:estacao|est|metro|trem)\.?(?: (?:da|de|do))? )?(?=\S)"
)
# abreviações comuns de nome de lugar: "vl" é sempre "vila" em nomes de estação de SP
_VL = re.compile(r"(?<!\S)vl\.?(?=\s|$)")
# "term"/"terminal" antes do nome: só é tirado quando o nome completo não existe
_TERMO = re.compile(r"^(?:terminal|term)\.?\s+")


def simplificar(texto: str) -> str:
    """normalizar + ignora hífen e prefixos como "estação da"."""
    return _PREFIXO.sub("", " ".join(normalizar(texto).replace("-", " ").split()))


def headway_medio(faixas: list[tuple[int, int, int]]) -> tuple[int, bool]:
    """Intervalo médio (s) entre 6h e 20h, ponderado pela duração de cada faixa.
    Devolve (segundos, True se caiu no valor padrão)."""
    total = soma = 0
    for ini, fim, h in faixas:
        sobre = min(fim, JANELA_FIM) - max(ini, JANELA_INICIO)
        if sobre > 0:
            total += sobre
            soma += sobre * h
    if total == 0:
        return HEADWAY_PADRAO, True
    return round(soma / total), False


def velocidade_comercial(curado: dict, rota: str, modal: str) -> dict | None:
    """Velocidade (km/h, já contando as paradas) usada no lugar do tempo do feed em trilhos."""
    cfg = curado.get("velocidades_comerciais")
    if not cfg or modal == "onibus":
        return None
    return cfg.get("por_rota", {}).get(rota) or cfg.get("padrao", {}).get(modal)


def carregar_curado(caminho: Path) -> dict:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


@dataclass
class Rede:
    grafo: nx.DiGraph
    feed: Feed
    # nome ou apelido normalizado -> stop_ids de metrô/trem
    estacoes: dict[str, set[str]]
    nomes_oficiais: dict[str, str]
    # termo que aponta para mais de uma estação -> opções a oferecer
    ambiguos: dict[str, list[str]] = field(default_factory=dict)


def _estacoes_trilhos(feed: Feed, curado: dict) -> tuple[dict[str, set[str]], dict[str, str]]:
    por_nome: dict[str, set[str]] = defaultdict(set)
    oficial: dict[str, str] = {}
    for tid, t in feed.trips.items():
        if feed.routes[t["rota"]]["modal"] == "onibus":
            continue
        for sid, _ in feed.stop_times.get(tid, []):
            nome = feed.stops[sid]["nome"]
            chave = normalizar(nome)
            por_nome[chave].add(sid)
            oficial[chave] = nome
    for nome_ofic, apelidos in curado.get("nomes_alternativos", {}).items():
        chave = normalizar(nome_ofic)
        if chave not in por_nome:
            continue
        for ap in apelidos:
            por_nome[normalizar(ap)] |= por_nome[chave]
            oficial.setdefault(normalizar(ap), oficial[chave])
    return dict(por_nome), oficial


def construir_rede(feed: Feed, curado: dict | None = None) -> Rede:
    curado = curado or {}
    g = nx.DiGraph()
    sem_frequencia = 0

    for tid, itens in feed.stop_times.items():
        trip = feed.trips[tid]
        faixas = feed.frequencies.get(tid, [])
        headway, padrao = headway_medio(faixas) if faixas else (HEADWAY_PADRAO, True)
        sem_frequencia += padrao
        espera = headway / 2
        info = {"rota": trip["rota"], "trip": tid, "sentido": trip["sentido"]}
        vel = velocidade_comercial(curado, trip["rota"], feed.routes[trip["rota"]]["modal"])
        metros = feed.distancias.get(tid)

        for i, (sid, t) in enumerate(itens):
            no = ("L", tid, i)
            g.add_edge(("P", sid), no, tipo="embarque", custo=espera, **info)
            g.add_edge(no, ("P", sid), tipo="desembarque", custo=0, **info)
            if i + 1 < len(itens):
                _, t2 = itens[i + 1]
                custo, fonte = t2 - t, "feed GTFS"
                if vel and metros:
                    custo = (metros[i + 1] - metros[i]) / (vel["kmh"] / 3.6)
                    fonte = vel["fonte"]
                g.add_edge(no, ("L", tid, i + 1), tipo="viagem", custo=custo,
                           fonte_tempo=fonte, **info)

    estacoes, oficiais = _estacoes_trilhos(feed, curado)

    # Baldeação: mesma estação com códigos diferentes (um por linha).
    cfg = curado.get("baldeacao_mesmo_nome")
    if cfg:
        grupos: dict[str, set[str]] = defaultdict(set)
        for tid, t in feed.trips.items():
            if feed.routes[t["rota"]]["modal"] == "onibus":
                continue
            for sid, _ in feed.stop_times.get(tid, []):
                grupos[normalizar(feed.stops[sid]["nome"])].add(sid)
        for ids in grupos.values():
            for a in ids:
                for b in ids:
                    if a != b:
                        g.add_edge(("P", a), ("P", b), tipo="baldeacao",
                                   custo=cfg["segundos"], fonte=cfg["fonte"])

    for m in curado.get("baldeacoes_manuais", []):
        ia = estacoes.get(normalizar(m["de"]), set())
        ib = estacoes.get(normalizar(m["para"]), set())
        for a in ia:
            for b in ib:
                for x, y in ((a, b), (b, a)):
                    g.add_edge(("P", x), ("P", y), tipo="baldeacao",
                               custo=m["segundos"], fonte=m["fonte"])

    g.graph["viagens_sem_frequencia"] = sem_frequencia
    ambiguos = {}
    for termo, opcoes in curado.get("nomes_ambiguos", {}).items():
        conhecidas = [oficiais[normalizar(o)] for o in opcoes if normalizar(o) in oficiais]
        if conhecidas:
            ambiguos[simplificar(termo)] = conhecidas
    return Rede(g, feed, estacoes, oficiais, ambiguos)


def _forma(texto: str) -> str:
    return " ".join(texto.replace("-", " ").split())


def _candidatas(texto: str) -> list[str]:
    """Jeitos de ler o texto, do mais literal ao mais livre. Só abreviação conhecida; nada de chute."""
    base = [_forma(normalizar(texto)), _forma(simplificar(texto))]
    base += [_forma(_VL.sub("vila", b)) for b in base]
    sem_termo = [_TERMO.sub("", b) for b in base]
    return list(dict.fromkeys(base + sem_termo))


def achar_estacao(rede: Rede, texto: str) -> tuple[str, set[str]] | None:
    """Acha uma estação de metrô/trem pelo nome ou apelido. None = não sabemos."""
    for forma in _candidatas(texto):
        chave = next((k for k in rede.estacoes if _forma(k) == forma), None)
        if chave and rede.estacoes[chave]:
            return rede.nomes_oficiais[chave], rede.estacoes[chave]
    return None
