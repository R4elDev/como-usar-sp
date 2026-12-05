"""Conversa no terminal, mostrando cada nó do grafo.

Uso:  uv run python conversar.py              (Amazon Bedrock, precisa do .env)
      uv run python conversar.py --simulado   (sem IA: só entende "de X para Y")
"""

import argparse
import sys
import uuid

from app.agents.modelos import criar_bedrock, criar_simulado
from app.config import Configuracao
from app.main import CURADO, GTFS_DIR, TARIFAS
from app.observabilidade import criar_rastreio
from app.services.conversa import Assistente
from app.services.grafo import carregar_curado, construir_rede
from app.services.gtfs import carregar


def descrever(no: str, saida: dict) -> str:
    if no == "entender":
        i = saida.get("intencao")
        if not i:
            return f"falhou ({saida.get('aviso_interno')})"
        campos = i.model_dump(exclude_none=True, exclude_defaults=True, exclude={"tipo"})
        return f"tipo={i.tipo} {campos or ''}"
    if no == "supervisor":
        if saida.get("proximo") == "planejar":
            return f"planejar: {saida['origem']} -> {saida['destino']}"
        return saida.get("proximo") or "responder"
    if no == "planejar" and saida.get("trajeto"):
        t = saida["trajeto"]
        return f"{len(t.etapas)} etapa(s), {t.minutos_total} min estimados"
    if no == "tarifar":
        f = saida["trajeto"].tarifa
        return f"R$ {f.valor_brl:.2f}" if f.valor_brl is not None else "não confirmada"
    if no == "validar":
        return "reprovado" if saida else "trajeto confere com o feed"
    if no == "responder":
        motivo = saida.get("aviso_interno")
        return f"texto pronto ({motivo})" if motivo else "resposta pronta"
    return ""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8" if not sys.stdin.isatty() else sys.stdin.encoding)
    args = argparse.ArgumentParser(description="Como Usar SP: conversa pelo grafo de IA")
    args.add_argument("--simulado", action="store_true", help="sem IA, para testar o grafo")
    a = args.parse_args()

    cfg = Configuracao()
    if not a.simulado and not cfg.tem_bedrock:
        sys.exit("Falta AWS_REGION e BEDROCK_MODEL_ID no .env. Ou use --simulado.")
    llm = criar_simulado() if a.simulado else criar_bedrock(cfg)
    cliente, rastreio = criar_rastreio(cfg)

    print("Carregando dados...")
    rede = construir_rede(carregar(GTFS_DIR), carregar_curado(CURADO))
    assistente = Assistente(llm, rede, TARIFAS, rastreio, cliente)
    conversa = str(uuid.uuid4())
    print(f"IA: {'SIMULADA (não é IA)' if a.simulado else cfg.bedrock_model_id}")
    print(f"Langfuse: {'ligado' if rastreio else 'desligado (sem chaves)'}")
    print('Escreva sua pergunta ("sair" encerra).')

    try:
        while True:
            texto = input("\nVocê: ").strip()
            if texto.lower() in ("sair", "exit", ""):
                break
            resposta = ""
            with assistente.turno(texto[:500], conversa) as (config, registrar):
                for passo in assistente.grafo.stream(
                    {"mensagem": texto[:500]}, config, stream_mode="updates"
                ):
                    for no, saida in passo.items():
                        saida = saida or {}
                        print(f"   [{no}] {descrever(no, saida)}")
                        resposta = saida.get("resposta") or resposta
                registrar(resposta)
            print(f"\nAssistente: {resposta}")
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        if cliente:
            cliente.flush()


if __name__ == "__main__":
    main()
