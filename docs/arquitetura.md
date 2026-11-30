# Arquitetura

Visão técnica do **Como Usar SP**. As decisões e os motivos estão em [`decisoes.md`](decisoes.md); as fontes de dados em [`fontes-de-dados.md`](fontes-de-dados.md).

## Visão geral

```mermaid
flowchart LR
    U[Usuário] --> F[Frontend<br/>Next.js + React]
    F -- SSE --> A[API FastAPI]
    A --> G[Grafo LangGraph]
    G --> T[Ferramentas<br/>rotas, tarifas, estações]
    T --> D[(Dataset curado<br/>metrô e trem)]
    T --> GEO[LocationIQ<br/>endereços e POIs]
    G --> LLM[Amazon Bedrock]
    G --> PG[(PostgreSQL<br/>checkpoints e sessões)]
    G -. traces .-> LF[Langfuse Cloud]
```

Um monólito modular: um único serviço de backend, um frontend e um banco.

## O grafo de IA

Cada nó é uma função sobre um estado compartilhado. **Só os nós marcados usam LLM.**

```mermaid
flowchart TD
    S([Pergunta]) --> IA[Intent Analyzer<br/>LLM]
    IA --> SUP{Supervisor}
    SUP -- falta informação --> RG
    SUP --> RP[Route Planner]
    SUP --> TI[Transport Information]
    RP --> FC[Fare Calculator]
    FC --> RV[Route Validator]
    TI --> RV
    RV -- inválido --> RP
    RV -- válido --> RG[Response Generator<br/>LLM]
    RG --> E([Resposta em streaming])
    RG -. assíncrono .-> QE[Quality Evaluator<br/>LLM-as-a-Judge]
```

| Nó | Usa LLM? | Responsabilidade |
|---|---|---|
| Intent Analyzer | Sim | Extrai origem, destino, preferências, restrições e o que falta |
| Supervisor | Não | Decide o próximo passo; pede esclarecimento se faltar dado |
| Route Planner | Não | Calcula trajetos e baldeações no grafo curado |
| Fare Calculator | Não | Calcula tarifa e integração a partir da tabela datada |
| Transport Information | Não | Informações operacionais disponíveis nos dados |
| Route Validator | Não | Confere estações, linhas, sentidos e baldeações contra o dataset |
| Response Generator | Sim | Transforma dados estruturados em instruções claras |
| Quality Evaluator | Sim | Avalia a resposta, fora do caminho crítico |

Se o validador reprovar uma rota, o fluxo volta ao planejador com um limite de tentativas (retry policy). Se a fonte de dados falhar, o gerador diz que não tem informação suficiente em vez de inventar.

## Dados

- **Rede metroferroviária:** dataset curado em `datasets/`, com estações, linhas, sentidos, conexões, tempos médios e aliases de nomes.
- **Ônibus:** GTFS da SPTrans (cadastro e login necessários; termos de uso a confirmar), carregado em `datasets/raw/` fora do Git.
- **Roteamento:** grafo NetworkX construído a partir do dataset curado e do GTFS. Limitação conhecida: tempos médios, sem horário exato de partida.
- **Tarifas:** `datasets/tarifas.json`, com data e fonte por valor.
- **Dados brutos de terceiros** ficam fora do Git (`datasets/raw/`).

## Observabilidade e avaliação

- Cada execução gera um trace no Langfuse com um span por nó, tokens, latência, custo e versão do prompt. Endereços e dados pessoais são mascarados antes do envio.
- **Avaliação determinística:** existência de estações e linhas, validade das conexões, coerência de sentidos, precisão das tarifas.
- **LLM-as-a-Judge:** clareza, relevância, completude, contextualização, fundamentação e facilidade para iniciantes.
- Dataset de avaliação em `datasets/avaliacao/`, com cenários simples, com baldeação, ambíguos, estações inexistentes e falha de fonte.

## Estrutura do repositório

```
como-usar-sp/
├── backend/          FastAPI, grafo, ferramentas, avaliações
├── frontend/         Next.js
├── datasets/         dataset curado, tarifas e avaliação
├── docs/             arquitetura, decisões e fontes de dados
├── infra/            reservado para a v2
├── build-in-public/  posts do projeto (texto e prints)
├── .github/workflows CI
└── docker-compose.yml
```

## O que ficou de fora do MVP

Aplicativo mobile, GPS em tempo real, navegação curva a curva, compra de passagens, microsserviços, Kubernetes, Terraform, Redis e OpenTelemetry. Detalhes no [README](../README.md).
