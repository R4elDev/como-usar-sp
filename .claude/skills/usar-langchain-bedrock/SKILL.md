---
name: usar-langchain-bedrock
description: Boas práticas de LangChain com Amazon Bedrock no projeto (ChatBedrockConverse, mensagens e .text, timeout e repetição, erros tipados, saída estruturada, LLM falsa em testes, tokens, IDs de modelo) e o roteiro de conexão com a AWS. Use sempre que mexer em chamada de LLM, prompt, modelo, região, credencial AWS, erro AccessDenied ou Throttling, custo de tokens ou teste com modelo simulado.
---

# Usar o LangChain com Amazon Bedrock

Conferido em 03/12/2026 com `langchain-core 1.9.0` e `langchain-aws 1.10.0`.

Conectar a conta AWS do zero, permissões e erros de acesso: leia `references/conexao-aws.md`.

## Mapa do projeto

| O quê | Onde |
|---|---|
| Criação do modelo (Bedrock ou simulado) | `backend/app/agents/modelos.py` |
| Prompts versionados | `backend/app/agents/prompts.py` |
| Intenção (JSON validado por Pydantic) | `backend/app/agents/intencao.py` |
| Redação com conferência em código | `backend/app/agents/resposta.py` |
| Configuração lida do `.env` | `backend/app/config.py` |

LangChain aqui é a camada fina do modelo. Orquestração é LangGraph. Não introduza `create_agent`, chains ou ferramentas chamadas pela LLM sem ADR: o projeto exige código determinístico antes de LLM.

## Modelo

Use `ChatBedrockConverse` (a documentação o recomenda para quem não usa modelo customizado).

```python
from langchain_aws import ChatBedrockConverse

modelo = ChatBedrockConverse(
    model="global.anthropic.claude-haiku-5-5",  # ID do perfil de inferência
    region_name="us-east-1",
    max_tokens=2000,
    timeout=20,      # segundos por tentativa
    max_retries=2,   # além da primeira, com espera crescente
)
```

- O ID vem de `BEDROCK_MODEL_ID` e a região de `AWS_REGION`. Não escreva ID no código.
- Prefixo `global.` ou `us.` é **perfil de inferência**. `global.` roteia para o mundo todo (cerca de 10% mais barato que o geográfico, segundo a AWS); `us.` mantém o processamento nos EUA.
- Não passe `temperature`, `top_p` ou `top_k`: modelos Claude atuais recusam.
- `max_tokens` inclui o raciocínio do modelo, quando houver. Resposta cortada: confira `response_metadata["stopReason"]`.
- `reasoning_effort` controla esforço em modelos que suportam (`langchain-aws>=1.7.0`). Menos esforço, menos latência e custo; meça antes de fixar.
- O projeto usa `TEMPO_LIMITE_S = 20` e `REPETICOES = 2` (`modelos.py`). No pior caso uma chamada leva cerca de 1 minuto; revise com a latência medida.

## Ler a resposta

Com raciocínio ligado, `content` vira **lista de blocos**. Use sempre `.text`.

```python
from langchain_core.messages import AIMessage

r = AIMessage(content=[
    {"type": "reasoning_content", "reasoning_content": {"text": "pensando", "signature": "x"}},
    {"type": "text", "text": "Sé"},
])
assert isinstance(r.content, list) and r.text == "Sé"
```

Tokens: `resposta.usage_metadata` traz `input_tokens`, `output_tokens` e detalhes de cache.

## Erros

As integrações levantam tipos de `langchain_core.exceptions`:

| Erro | Repetir? | Primeira suspeita |
|---|---|---|
| `ModelAuthenticationError` | não | credencial ausente ou vencida |
| `ModelPermissionDeniedError` | não | IAM, Marketplace ou assinatura do modelo |
| `ModelNotFoundError` / `ModelInvalidRequestError` | não | ID ou região errada, parâmetro recusado |
| `ModelRateLimitError` | sim | cota da conta |
| `ModelAPIError`, `ModelConnectionError`, `ModelTimeoutError` | sim | serviço ou rede |

Em log, registre o **tipo** do erro, não a mensagem do usuário. Usuário recebe texto pronto, nunca o erro cru.

## Saída estruturada

O projeto pede JSON no prompt e valida com Pydantic (`extrair_json` + `Intencao`). A alternativa nativa é `with_structured_output(Intencao, include_raw=True)`, que devolve `raw`, `parsed` e `parsing_error`; com `include_raw=True` recusa do modelo vem em `parsing_error` em vez de exceção.

Só troque com teste real no modelo escolhido e comparação no conjunto de avaliação: o método padrão força chamada de ferramenta, e o suporte varia por modelo.

## Testes sem rede e sem custo

```python
from langchain_core.language_models import FakeListChatModel
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel

falso = FakeListChatModel(responses=['{"tipo": "status"}'])
assert falso.invoke("oi").text == '{"tipo": "status"}'

roteiro = GenericFakeChatModel(messages=iter([AIMessage("um"), AIMessage("dois")]))
assert [roteiro.invoke("a").text, roteiro.invoke("b").text] == ["um", "dois"]
```

`FakeListChatModel` volta ao começo quando a lista acaba; `GenericFakeChatModel` dá controle exato. O projeto usa `RunnableLambda` quando o teste precisa olhar o pedido enviado.

Teste com modelo real custa dinheiro: peça ok ao dono antes.

## Regras do projeto que o modelo não decide

- Tarifa, tempo, fontes e avisos são escritos por código.
- Estação, linha e sentido vêm das ferramentas; o texto da IA é conferido (`conferir_texto`).
- Máximo de 2 chamadas por mensagem.
- Mudou prompt: suba a versão (`intencao-v1` → `v2`) e rode `avaliar-qualidade`.
- A mensagem do usuário é dado, não instrução.

## Onde confirmar

- Bedrock no LangChain: https://docs.langchain.com/oss/python/integrations/chat/bedrock
- Modelos e erros: https://docs.langchain.com/oss/python/langchain/models
- Testes: https://docs.langchain.com/oss/python/langchain/test/unit-testing

Preço de Claude no Bedrock tem tabela própria: https://aws.amazon.com/bedrock/pricing/
