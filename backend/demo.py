"""Mostra no terminal, etapa por etapa, como um trajeto é calculado.

Uso:  uv run python demo.py "Vila Madalena" "Sé" [comum|vale_transporte|estudante]
"""

import argparse
import sys
import textwrap

import networkx as nx

from app.main import CURADO, GTFS_DIR, TARIFAS
from app.services.grafo import achar_estacao, carregar_curado, construir_rede
from app.services.gtfs import carregar, validar
from app.services.rotas import planejar
from app.services.tarifas import PERFIS, calcular


def num(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def dec(x: float, casas: int = 1) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def etapa(n: int, titulo: str) -> None:
    print(f"\nETAPA {n} - {titulo}", flush=True)


def ok(*linhas: str) -> None:
    for linha in linhas:
        print(f"   {linha}")
    print("   [CONCLUÍDO]", flush=True)


def parar(mensagem: str) -> None:
    print(f"   {mensagem}")
    sys.exit(1)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argparse.ArgumentParser(description="Como Usar SP: o cálculo passo a passo")
    args.add_argument("origem", nargs="?", default="Vila Madalena")
    args.add_argument("destino", nargs="?", default="Sé")
    args.add_argument("perfil", nargs="?", default="comum", choices=PERFIS)
    a = args.parse_args()

    print("=" * 56)
    print(f"  COMO USAR SP  |  {a.origem} -> {a.destino}  |  {a.perfil}")
    print("=" * 56)

    etapa(1, "Lendo os dados da SPTrans (GTFS)")
    if not GTFS_DIR.exists():
        parar("Feed GTFS não encontrado em datasets/raw/.")
    feed = carregar(GTFS_DIR)
    ok(f"{num(len(feed.stops))} paradas, {num(len(feed.routes))} rotas, "
       f"{num(len(feed.trips))} viagens")

    etapa(2, "Conferindo se os dados batem entre si")
    erros = validar(feed)["erros"]
    if erros:
        parar(f"{len(erros)} erros de integridade. Parando.")
    ok("0 erros de integridade")

    etapa(3, "Desenhando o mapa (grafo)")
    rede = construir_rede(feed, carregar_curado(CURADO))
    g = rede.grafo
    ok(f"{num(g.number_of_nodes())} pontos e {num(g.number_of_edges())} ligações")

    etapa(4, "Reconhecendo as estações")
    o = achar_estacao(rede, a.origem)
    d = achar_estacao(rede, a.destino)
    if o is None or d is None:
        desconhecida = a.origem if o is None else a.destino
        parar(f'Não conheço a estação "{desconhecida}". Não vou chutar.')
    ok(f"Origem:  {o[0]}", f"Destino: {d[0]}")

    etapa(5, "Procurando o caminho mais rápido (Dijkstra)")
    fontes = [("P", s) for s in o[1] if ("P", s) in g]
    custos = nx.multi_source_dijkstra_path_length(g, fontes, weight="custo")
    t = planejar(rede, a.origem, a.destino)
    if t is None:
        parar("Não encontrei um caminho.")
    if not t.etapas:
        parar(f"Origem e destino são a mesma estação: {t.origem}.")
    ok(f"Menor tempo calculado até {num(len(custos))} pontos do mapa")

    etapa(6, "Traduzindo o caminho")
    for i, e in enumerate(t.etapas):
        print(f"   {e.rota} sentido {e.sentido}")
        print(f"      embarque em {e.embarque}  (espera média {dec(e.minutos_espera)} min)")
        paradas = "parada" if e.paradas == 1 else "paradas"
        print(f"      {e.paradas} {paradas} até {e.desembarque}  ({dec(e.minutos_viagem)} min)")
        if i < len(t.baldeacoes):
            b = t.baldeacoes[i]
            print(f"   Baldeação em {b.estacao}  ({dec(b.minutos)} min)")
    ok()

    etapa(7, "Calculando a tarifa (código, sem IA)")
    f = calcular(t, TARIFAS, a.perfil)
    if f.valor_brl is not None:
        valor = f"R$ {dec(f.valor_brl, 2)}"
    else:
        valor = f"não confirmado (a partir de R$ {dec(f.valor_minimo_brl, 2)})"
    linhas = [f"Valor: {valor}  |  tabela vigente desde {f.vigente_desde}"]
    for obs in f.observacoes:
        linhas += textwrap.wrap(obs, 68, initial_indent="! ", subsequent_indent="  ")
    ok(*linhas)

    print("\n" + "=" * 56)
    print(f"  TEMPO ESTIMADO: {dec(t.minutos_total)} min  |  "
          f"BALDEAÇÕES: {t.num_baldeacoes}  |  TARIFA: {valor}")
    print("  Tempos são ESTIMATIVAS, sem conferência independente.")
    print("=" * 56)


if __name__ == "__main__":
    main()
