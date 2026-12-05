"""Roda os cenários de datasets/avaliacao.

    uv run python avaliar.py          # intenção do gabarito no lugar da IA: testa o código, sem custo
    uv run python avaliar.py --real   # Bedrock de verdade: testa a IA, com custo, e grava o relatório
    uv run python avaliar.py --real --juiz   # e o juiz dá notas aos textos de trajeto
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from statistics import mean, median

from fastapi.testclient import TestClient
from langchain_core.callbacks import get_usage_metadata_callback
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.agents.modelos import criar_bedrock
from app.agents.prompts import VERSAO_INTENCAO, VERSAO_RESPOSTA
from app.config import Configuracao
from app.evaluation.deterministicas import carregar_cenarios, conferir
from app.evaluation.judge import CRITERIOS, julgar
from app.main import CURADO, GTFS_DIR, RAIZ, TARIFAS, app
from app.observabilidade import criar_rastreio
from app.services.conversa import Assistente
from app.services.grafo import Rede, carregar_curado, construir_rede
from app.services.gtfs import carregar


def llm_do_gabarito(turnos: list[dict]):
    """Devolve a intenção certa de cada turno; a redação fica com o texto pronto do código."""
    fila = [t["intencao"] for t in turnos]

    def responder(mensagens):
        if '"tipo"' in mensagens[0].content:
            return AIMessage(json.dumps(fila.pop(0), ensure_ascii=False))
        return AIMessage("")

    return RunnableLambda(responder, name="gabarito")


def sem_dados() -> list[str]:
    """API sem o feed carregado: é a falha da fonte de dados."""
    anterior = getattr(app.state, "rede", None)
    app.state.rede = None
    try:  # sem "with": o lifespan não roda e nada é recarregado
        resposta = TestClient(app).get("/trajeto", params={"origem": "Sé", "destino": "Luz"})
    finally:
        app.state.rede = anterior
    codigo = resposta.status_code
    return [] if codigo == 503 else [f"respondeu {codigo} sem dados, esperado 503"]


def rodar(rede: Rede, modelo=None, rastreio=None, cliente=None, rodada: str = "local") -> list[dict]:
    resultados = []
    for c in carregar_cenarios():
        r = {"id": c["id"], "categoria": c["categoria"], "falhas": [], "segundos": [], "reservas": []}
        r["textos"] = []  # textos que a IA escreveu e foram entregues: o que o juiz avalia
        if c.get("falha") == "sem_dados":
            r["falhas"] = sem_dados()
            resultados.append(r)
            continue
        a = Assistente(modelo or llm_do_gabarito(c["turnos"]), rede, TARIFAS, rastreio, cliente)
        sessao = f"{rodada}-{c['id']}"
        for n, turno in enumerate(c["turnos"], 1):
            inicio = time.perf_counter()
            resposta = a.perguntar(turno["pergunta"], sessao)
            r["segundos"].append(time.perf_counter() - inicio)
            r["falhas"] += [f"turno {n}: {f}" for f in conferir(resposta, turno["esperado"], rede)]
            estado = a.grafo.get_state(a.configuracao(sessao)).values
            if modelo and resposta.trajeto:
                if estado.get("aviso_interno"):
                    r["reservas"].append(estado["aviso_interno"])
                else:
                    antes = " / ".join(t["pergunta"] for t in c["turnos"][: n - 1])
                    r["textos"].append(
                        {
                            "caso": f"{c['id']} t{n}",
                            "sessao": sessao,
                            "pergunta": (f"(antes: {antes}) " if antes else "") + turno["pergunta"],
                            "dados": resposta.trajeto.model_dump(
                                mode="json", include={"origem", "destino", "etapas", "baldeacoes"}
                            ),
                            # o rodapé é do código: o juiz só vê o que a IA escreveu
                            "texto": resposta.resposta.split("\n\nTempo estimado:")[0],
                        }
                    )
        if cliente:
            cliente.create_score(
                session_id=sessao,
                name="regras",
                value=0.0 if r["falhas"] else 1.0,
                data_type="NUMERIC",
                comment="; ".join(r["falhas"])[:500] or None,
            )
        resultados.append(r)
    return resultados


def julgar_textos(resultados: list[dict], llm, config, cliente) -> list[dict]:
    notas = []
    for item in (t for r in resultados for t in r["textos"]):
        try:
            v = julgar(llm, item["pergunta"], item["dados"], item["texto"], config)
        except Exception as erro:  # noqa: BLE001 - um veredito inválido não derruba a rodada
            notas.append({"caso": item["caso"], "veredito": None, "erro": type(erro).__name__})
            continue
        notas.append({"caso": item["caso"], "veredito": v, "texto": item["texto"]})
        if cliente:
            for criterio in CRITERIOS:
                cliente.create_score(
                    session_id=item["sessao"],
                    name=f"juiz_{criterio}",
                    value=float(getattr(v, criterio)),
                    data_type="NUMERIC",
                    comment=f"{item['caso']}: {v.motivo}"[:500],
                    score_id=f"{item['sessao']}-{item['caso'].split()[-1]}-{criterio}",
                )
    return notas


def relatorio_do_juiz(notas: list[dict], tokens: dict) -> str:
    validas = [n for n in notas if n["veredito"]]
    linhas = [
        "",
        "## Notas do juiz (1 a 5)",
        "",
        f"- {len(validas)} textos avaliados; {len(notas) - len(validas)} veredito(s) inválido(s)",
        *[f"  - inválido: {n['caso']} ({n['erro']})" for n in notas if not n["veredito"]],
        (f"- Tokens do juiz: {tokens.get('input_tokens', 0)} de entrada, "
         f"{tokens.get('output_tokens', 0)} de saída"),
    ]
    if not validas:
        return "\n".join(linhas) + "\n"
    medias = " | ".join(f"{mean(getattr(n['veredito'], c) for n in validas):.1f}" for c in CRITERIOS)
    linhas += [
        "",
        "| Caso | Clareza | Relevância | Completude | Fundamentação | Iniciante | Motivo |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {n['caso']} | "
            + " | ".join(str(getattr(n["veredito"], c)) for c in CRITERIOS)
            + f" | {n['veredito'].motivo.replace('|', '/')} |"
            for n in validas
        ],
        f"| **média** | {medias} | |",
        "",
        "## Textos avaliados",
        "",
        *[f"**{n['caso']}**\n\n> " + n["texto"].replace("\n", "\n> ") + "\n" for n in validas],
        "O juiz é o mesmo modelo que escreve e foi calibrado em 12 casos: sinal, não garantia.",
    ]
    return "\n".join(linhas) + "\n"


def relatorio(resultados: list[dict], modelo: str, tokens: dict) -> str:
    ok = sum(not r["falhas"] for r in resultados)
    tempos = sorted(s for r in resultados for s in r["segundos"])
    reservas = [m for r in resultados for m in r["reservas"]]
    linhas = [
        f"# Avaliação por regras — {datetime.now():%d/%m/%Y}",
        "",
        f"- Modelo: `{modelo}`; prompts `{VERSAO_INTENCAO}` e `{VERSAO_RESPOSTA}`",
        f"- Cenários aprovados: **{ok} de {len(resultados)}**",
        (f"- Mensagens: {len(tempos)}; tempo médio {mean(tempos):.1f} s, mediana "
         f"{median(tempos):.1f} s, maior {tempos[-1]:.1f} s"),
        (f"- Tokens: {tokens.get('input_tokens', 0)} de entrada, "
         f"{tokens.get('output_tokens', 0)} de saída"),
        f"- Textos da IA trocados pelo texto pronto: {len(reservas)}",
        *[f"  - {m}" for m in reservas],
        "",
        "| Cenário | Categoria | Resultado |",
        "|---|---|---|",
        *[f"| {r['id']} | {r['categoria']} | {'; '.join(r['falhas']) or 'ok'} |" for r in resultados],
        "",
        "Limites: uma única rodada, poucos cenários; regras não medem clareza (isso é o judge).",
        "O gabarito das rotas vem do próprio planejador sobre o GTFS: não prova a rota no mundo real.",
    ]
    return "\n".join(linhas) + "\n"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argparse.ArgumentParser(description="Avaliação por regras")
    args.add_argument("--real", action="store_true", help="usa o Bedrock (tem custo)")
    args.add_argument("--juiz", action="store_true", help="com --real, dá notas aos textos")
    a = args.parse_args()
    if not GTFS_DIR.exists():
        print("GTFS não encontrado em datasets/raw/.")
        return 2
    rede = construir_rede(carregar(GTFS_DIR), carregar_curado(CURADO))
    if not a.real:
        resultados = rodar(rede)
    else:
        cfg = Configuracao()
        cliente, rastreio = criar_rastreio(cfg)
        rodada = f"aval-{datetime.now():%Y%m%d-%H%M%S}"
        with get_usage_metadata_callback() as uso:
            modelo = criar_bedrock(cfg)
            resultados = rodar(rede, modelo, rastreio, cliente, rodada)
        tokens = next(iter(uso.usage_metadata.values()), {})
        texto = relatorio(resultados, cfg.bedrock_model_id, tokens)
        if a.juiz:
            config = {"callbacks": [rastreio]} if rastreio else None
            with get_usage_metadata_callback() as uso_juiz:
                notas = julgar_textos(resultados, modelo, config, cliente)
            texto += relatorio_do_juiz(notas, next(iter(uso_juiz.usage_metadata.values()), {}))
        destino = RAIZ / "docs" / "avaliacoes" / f"{datetime.now():%Y-%m-%d}.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
        if cliente:
            cliente.flush()
        print(texto)
    for r in resultados:
        print(("ok    " if not r["falhas"] else "FALHOU"), r["id"], "; ".join(r["falhas"]))
    ok = sum(not r["falhas"] for r in resultados)
    print(f"\n{ok} de {len(resultados)} cenários aprovados")
    return 0 if ok == len(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
