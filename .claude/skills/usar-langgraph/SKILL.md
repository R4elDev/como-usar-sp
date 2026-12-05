---
name: usar-langgraph
description: Boas práticas de LangGraph conferidas na documentação oficial e nas versões do projeto (estado, reducers, arestas condicionais, Command, checkpointer e thread_id, retry, error handler, streaming, testes). Use sempre que for escrever, alterar, depurar, testar ou explicar um grafo, nó, aresta, memória de conversa ou streaming em backend/app/graphs, mesmo que ninguém diga "LangGraph".
---

# Usar o LangGraph

Para o **procedimento** de um nó novo (LLM ou código, testes, docs), siga `criar-no-do-grafo`. Aqui está **como o framework funciona** e onde ele costuma enganar.

Conferido em 03/12/2026 com `langgraph 1.2.25` e `langgraph-checkpoint 4.3.2`.

## Mapa do projeto

| O quê | Onde |
|---|---|
| Montagem do grafo e nós | `backend/app/graphs/assistente.py` (`montar_grafo`) |
| Estado (Pydantic) | `backend/app/schemas/conversa.py` (`Estado`) |
| Memória e config por conversa | `backend/app/services/conversa.py` |
| Testes com LLM falsa | `backend/tests/test_assistente.py` |
| Ver nó por nó | `cd backend && uv run python conversar.py --simulado` |

## Modelo mental

- **Estado** é a ficha compartilhada. Cada nó devolve **só os campos que mudou**.
- Sem reducer, o valor novo **substitui** o antigo. Com `Annotated[list, operator.add]`, **acumula**. Para conversa em mensagens, `add_messages`.
- O grafo anda em **super-steps**. Duas arestas saindo do mesmo nó rodam os destinos **em paralelo**.
- Por nó, escolha **aresta fixa** ou **rota dinâmica** (condicional ou `Command`), nunca as duas: os dois caminhos podem rodar.

```python
from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from pydantic import BaseModel


class Estado(BaseModel):
    mensagem: str = ""
    destino: str | None = None
    resposta: str = ""


def entender(estado: Estado) -> dict:
    return {"destino": estado.mensagem.strip() or None}


def decidir(estado: Estado) -> str:
    return "responder" if estado.destino else "perguntar"


def responder(estado: Estado) -> dict:
    return {"resposta": f"Vamos para {estado.destino}."}


def perguntar(estado: Estado) -> dict:
    return {"resposta": "Para onde você vai?"}


g = StateGraph(Estado)
g.add_node("entender", entender)
g.add_node("responder", responder)
g.add_node("perguntar", perguntar)
g.add_edge(START, "entender")
g.add_conditional_edges("entender", decidir, ["responder", "perguntar"])
g.add_edge("responder", END)
g.add_edge("perguntar", END)
grafo = g.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "conversa-1"}}
saida = grafo.invoke({"mensagem": "Sé"}, config)
assert saida["resposta"] == "Vamos para Sé."


# Command: quando o mesmo passo precisa atualizar o estado E escolher o caminho
def porteiro(estado: Estado) -> Command[Literal["responder", "perguntar"]]:
    destino = estado.mensagem.strip() or None
    return Command(update={"destino": destino}, goto="responder" if destino else "perguntar")
```

Só roteamento: aresta condicional. Roteamento mais atualização: `Command`, com o `Literal` no tipo de retorno para o desenho do grafo sair certo.

## Memória e continuação

- Com checkpointer, `thread_id` é obrigatório e é a chave da conversa. No projeto é o `conversa_id`.
- Nova pergunta: `invoke({...dict...}, config)`. Entra no estado salvo e **recomeça do START**.
- **Não** passe `Command(update=...)` para continuar conversa: qualquer `Command` na entrada retoma do último checkpoint e a conversa parece travada. `Command(resume=...)` é só para responder um `interrupt()`.
- Campo que vale só para a mensagem atual precisa ser **zerado** por um nó (o `entender` faz isso). Senão a resposta antiga vaza para a pergunta nova.
- `InMemorySaver` some ao reiniciar (ADR-014). Em produção: `langgraph-checkpoint-postgres` (`PostgresSaver`, chamar `.setup()` uma vez), instalado à parte.
- Tipos próprios no estado precisam estar em `allowed_msgpack_modules` do `JsonPlusSerializer`. Criou classe nova no estado, acrescente em `_TIPOS_DO_ESTADO`.
- Mudar esquema: adicionar ou remover campo é compatível; **renomear perde** o valor salvo; mudar tipo pode quebrar conversas antigas.

## Falhas

- Um nó é a unidade de **retry** e de checkpoint: ao repetir, a função roda **inteira** de novo. Efeito externo precisa ser seguro para repetir.
- `RetryPolicy` padrão (3 tentativas) **não** repete `ValueError`, `TypeError`, `RuntimeError`, `LookupError`, `OSError` e outros erros "de programação".
- Se o nó captura a exceção, o retry **nunca dispara**. Hoje `entender` e `redigir` capturam de propósito e devolvem texto pronto: a repetição de rede fica no cliente do modelo (veja `usar-langchain-bedrock`).
- `error_handler=` roda depois de esgotar o retry; `set_node_defaults()` aplica a todos os nós.
- `timeout=` em nó só funciona em nó **async**; nó síncrono com timeout é recusado na compilação.
- Laço no grafo exige saída testável e contador. `recursion_limit` vai no topo do `config`, não em `configurable`. O padrão é muito alto (cerca de 10 mil passos), não conte com ele como freio.

```python
from langgraph.errors import NodeError
from langgraph.types import RetryPolicy

tentativas = []


def instavel(estado: Estado) -> dict:
    tentativas.append(1)
    raise ConnectionError("caiu")


def socorro(estado: Estado, error: NodeError) -> dict:
    return {"resposta": "Não consegui agora. Tente de novo."}


f = StateGraph(Estado)
f.add_node(
    "instavel",
    instavel,
    retry_policy=RetryPolicy(max_attempts=2, initial_interval=0.01, retry_on=ConnectionError),
    error_handler=socorro,
)
f.add_edge(START, "instavel")
assert f.compile().invoke({})["resposta"].startswith("Não consegui")
assert len(tentativas) == 2
```

## Streaming (Dia 5, SSE)

| `stream_mode` | Entrega |
|---|---|
| `updates` | o que cada nó mudou (usado no `conversar.py`) |
| `values` | o estado inteiro a cada passo |
| `messages` | tokens da LLM, com metadados do nó (`metadata["langgraph_node"]`) |
| `custom` | o que o nó mandar via `get_stream_writer()` |

Prefira `version="v2"`: todo pedaço vem como `{"type", "ns", "data"}`.

```python
partes = list(grafo.stream({"mensagem": "Luz"}, config, stream_mode="updates", version="v2"))
assert partes[0]["type"] == "updates" and "entender" in partes[0]["data"]
```

Atenção no projeto: o texto da IA passa por conferência **depois** de pronto (ADR-013). Mandar tokens do `responder` direto para a tela mostraria texto ainda não conferido. Transmita progresso por nó e só então o texto aprovado, ou registre nova decisão.

## Testes

- Compile um grafo novo por teste, com checkpointer novo.
- Um nó isolado: `grafo.nodes["nome"].invoke(...)` (ignora o checkpointer). Com estado Pydantic passe a **instância** (`Estado(...)`): um dicionário chega cru ao nó e quebra no primeiro `estado.campo`.
- Trecho do meio: `update_state(config, valores, as_node="anterior")` e `invoke(None, config, interrupt_after="ultimo")`.
- Conferir memória: `grafo.get_state(config).values`.

```python
assert grafo.nodes["responder"].invoke(Estado(destino="Luz"))["resposta"] == "Vamos para Luz."
assert grafo.get_state(config).values["destino"] == "Luz"
```

## Onde confirmar

Acrescente `.md` à URL para ler em texto puro. Índice: https://docs.langchain.com/llms.txt

- Grafo: https://docs.langchain.com/oss/python/langgraph/graph-api
- Memória: https://docs.langchain.com/oss/python/langgraph/checkpointers
- Falhas: https://docs.langchain.com/oss/python/langgraph/fault-tolerance
- Streaming: https://docs.langchain.com/oss/python/langgraph/streaming
- Testes: https://docs.langchain.com/oss/python/langgraph/test

## Verificação

`cd backend && uv run pytest -q && uv run ruff check .`

Mudou a versão do LangGraph? Releia as páginas acima e rode os blocos de código desta skill antes de confiar neles.
