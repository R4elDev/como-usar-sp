---
name: criar-no-do-grafo
description: Procedimento para criar ou alterar um nó do grafo LangGraph (Intent Analyzer, Supervisor, Route Planner, Fare Calculator, Transport Information, Route Validator, Response Generator, Quality Evaluator). Use ao mexer em backend/app/graphs, agents ou tools.
---

# Criar ou alterar um nó do grafo

## Decida primeiro: LLM ou código?

**Padrão é código.** Só usam LLM: Intent Analyzer, Response Generator e Quality Evaluator (este de forma assíncrona). Route Planner, Fare Calculator, Transport Information e Route Validator são **funções puras** sobre dados.

Pergunta de decisão: "isso pode ser resolvido por regra ou consulta a dados?" Se sim, é código. Se um nó novo pedir LLM, registre ADR (`registrar-decisao`).

## Passos

1. **Estado:** defina em `backend/app/schemas/` os campos que o nó lê e escreve (Pydantic). Nada de dicionário solto.
2. **Função do nó** em `backend/app/graphs/` ou `agents/`: entrada = estado, saída = **atualização parcial** do estado. Sem efeito colateral escondido.
3. **Ferramentas** em `backend/app/tools/`: só acesso a dados e cálculo. Sem lógica de conversa.
4. **Arestas:** ligue o nó. Para decisão (por exemplo, rota válida ou inválida, falta informação), use aresta condicional com condição **testável**.
5. **Falhas:** defina retry policy com limite (o validador reprovado volta ao planejador, no máximo N vezes) e o fallback: dizer que falta informação, nunca inventar.
6. **Observabilidade:** um span por nó no Langfuse, com entradas e saídas **mascaradas** (endereços e dados pessoais). Registre versão do prompt se usar LLM.
7. **Testes** (Pytest): um caso feliz, um caso de falha e um de dado ausente. Nós sem LLM têm teste puramente determinístico. Nós com LLM usam resposta simulada.
8. **Documente:** atualize a tabela de nós em `docs/arquitetura.md`.
9. Commit por nó: `feat(graph): nó <nome>`.

## Nós e responsabilidades

| Nó | LLM | Faz |
|---|---|---|
| Intent Analyzer | sim | origem, destino, preferências, restrições, o que falta |
| Supervisor | não | decide o próximo passo; pede esclarecimento |
| Route Planner | não | trajetos e baldeações no grafo |
| Fare Calculator | não | tarifa e integração da tabela datada |
| Transport Information | não | informação operacional **disponível nos dados** |
| Route Validator | não | confere estações, linhas, sentidos e baldeações contra os dados |
| Response Generator | sim | instruções claras a partir de dados estruturados |
| Quality Evaluator | sim | avalia fora do caminho crítico |

## Verificação

- O nó sem LLM roda em teste sem rede e sem chave.
- A resposta final só contém estações, linhas e valores presentes no estado vindo das ferramentas.
- O trace mostra o span do nó e não vaza endereço.

## Não fazer

- Não coloque cálculo de tarifa ou escolha de rota dentro do prompt.
- Não deixe o Response Generator buscar dados por conta própria.
- Não adicione chamada de LLM no caminho crítico só por conveniência: custa latência e dinheiro.
