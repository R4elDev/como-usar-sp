---
name: usar-langfuse
description: Boas práticas de Langfuse (SDK Python v5) no projeto - integração com LangChain e LangGraph, sessões, nomes e entrada/saída de traces, máscara de dados pessoais, ambiente, custo, flush e experimentos. Use sempre que mexer em observabilidade, trace, span, mascaramento, custo, latência, dataset ou avaliação, ou quando um trace não aparecer ou mostrar dado que não devia.
---

# Usar o Langfuse

Conferido em 03/12/2026 com `langfuse 5.3.0`. Primeiros traces enviados em 03/12/2026 (projeto `como-usar-sp`, região EU), com a IA simulada: sessão, raiz e máscara conferidas pela API. O que depende de LLM real (modelo, tokens, custo) ainda não foi visto. Pendências da auditoria: `environment` está `default`; `intencao-v1`/`resposta-v1` levam a versão no nome; as funções de rota aparecem como spans.

## Mapa do projeto

| O quê | Onde |
|---|---|
| Máscara e criação do cliente | `backend/app/observabilidade.py` |
| Sessão e callbacks por conversa | `backend/app/services/conversa.py` (`configuracao`) |
| Prova do que sairia da máquina | `backend/tests/test_observabilidade.py` |
| Chaves | `.env`: `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST` |

`LANGFUSE_HOST` é lido pelo nosso `config.py` e passado como `base_url`. A documentação atual usa `LANGFUSE_BASE_URL` para quem deixa o SDK ler o ambiente sozinho.

## Como um trace se organiza

| Nível | No projeto |
|---|---|
| Sessão | a conversa inteira (`session_id` = `conversa_id`) |
| Trace | **uma mensagem**: raiz `responder-mensagem`, entrada = pergunta, saída = resposta |
| Observação | span `grafo` e, dentro dele, cada nó; a chamada de LLM aparece como *generation*, com modelo e tokens |

A raiz é aberta por `Assistente.turno()`. Quem chamar o grafo por fora dele (stream, SSE no Dia 5) precisa usar `turno()` e registrar a resposta.

Ligação com LangGraph: um `CallbackHandler()` em `config["callbacks"]`. Atributos por chamada vão em `config["metadata"]`: `langfuse_session_id`, `langfuse_user_id`, `langfuse_tags`. Fora do LangChain, use `propagate_attributes(session_id=...)`.

## Boas práticas de trace

- **Nomes são como API:** estáveis, com verbo, sem valores variáveis nem nome do modelo. Renomear um nó quebra filtros e avaliadores.
- A entrada e a saída da **raiz** são o que avaliadores e a tabela mostram: só pergunta e resposta. O estado inteiro fica no span `grafo`.
- Separe `environment` (`development`, `production`) para teste não sujar métrica. Ainda não definimos.
- Metadado para contexto (versão do prompt, rota); tag só para poucos rótulos conhecidos na criação.
- Resultado de avaliação é **score**, não tag.

## Máscara (regra do projeto: nada pessoal sai)

O SDK tem dois ganchos:

| Gancho | Situação | Cobre |
|---|---|---|
| `mask_otel_spans` | **recomendado, é o do projeto** | atributos finais, na hora de exportar, inclusive de instrumentação de terceiros |
| `mask` | legado | só o que passa pelas funções do SDK |

O nosso é `mascarar_spans`. Ao mexer nele:

- Objetos viajam como JSON em texto, com acentos escapados: abrir, mascarar e fechar (`_mascarar_atributo`).
- Identificadores de sessão ficam fora da máscara (`_ATRIBUTOS_DE_ID`).
- O gancho muda **só atributos**. Nome de span e **eventos** saem como estão. Uma exceção que atravessa um span vira evento com a mensagem e a pilha: por isso `turno()` captura, registra só o tipo e relança fora do span. Span manual novo precisa do mesmo cuidado, e de teste.
- Se a função lançar exceção, o lote inteiro é descartado (não vaza, mas o trace some).
- Precisa ser rápida e sem rede.

```python
from app.observabilidade import mascarar_spans

assert callable(mascarar_spans)
```

Em teste, use uma `public_key` diferente por cliente: o SDK reaproveita o cliente pela chave.

Limite que continua valendo em qualquer gancho: nossos padrões não reconhecem nome de pessoa nem endereço sem "rua", "avenida" e afins.

## Entrega dos dados

O envio é em fila, em segundo plano. Script curto precisa de `cliente.flush()` ao final (ou `shutdown()`), como em `conversar.py` e no `lifespan` da API. Trace sumido: confira chaves, região do `LANGFUSE_HOST` e se houve flush.

## Custo e latência

O custo é informado na chamada ou **inferido** casando o nome do modelo com uma definição de preço (regex). O ID do Bedrock (`global.anthropic...`) pode não casar com as definições padrão: **conferir no primeiro trace** e, se o custo vier vazio, criar em Project Settings → Models uma definição com o preço do Bedrock.

## Experimentos (Dia 4)

```python
from langfuse import Evaluation


def estacoes_certas(*, input, output, expected_output, metadata=None, **_):
    ok = expected_output.lower() in output.lower()
    return Evaluation(name="destino_correto", value=1.0 if ok else 0.0)


assert estacoes_certas(input="x", output="Desça na Sé", expected_output="Sé").value == 1.0

# com cliente configurado (envia dados e chama o modelo: custa dinheiro):
# cliente.run_experiment(name="trajetos-v1", data=[{"input": ..., "expected_output": ...}],
#                        task=lambda *, item, **_: ..., evaluators=[estacoes_certas])
```

Com dados locais o item é um dicionário (`item["input"]`); com dataset do Langfuse é objeto (`item.input`). O gabarito vem do GTFS (skill `avaliar-qualidade`).

## Não escrever código contra API antiga

Os endpoints públicos da v3 foram removidos no Langfuse Cloud em 16/11/2026. Use o SDK atual. Exemplos com `from langfuse.callback import CallbackHandler` são da v2.

## Onde confirmar

Toda página aceita `.md` no fim. Índice: https://langfuse.com/llms.txt · Busca: `curl -sG https://langfuse.com/api/search-docs --data-urlencode "query=..."`

- https://langfuse.com/integrations/frameworks/langchain
- https://langfuse.com/docs/observability/best-practices
- https://langfuse.com/docs/observability/features/masking
- https://langfuse.com/docs/observability/features/token-and-cost-tracking
- https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk

## Verificação

`cd backend && uv run pytest tests/test_observabilidade.py -q`
