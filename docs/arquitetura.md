# Arquitetura

Visão técnica do **Como Usar SP**. As decisões e os motivos estão em [`decisoes.md`](decisoes.md); as fontes de dados em [`fontes-de-dados.md`](fontes-de-dados.md).

## Visão geral

```mermaid
flowchart LR
    U[Usuário] --> F[Frontend<br/>Next.js + React]
    F -- SSE --> A[API FastAPI]
    A --> G[Grafo LangGraph]
    G --> T[Ferramentas<br/>rotas, tarifas, estações]
    T --> D[(GTFS SPTrans<br/>+ camada curada)]
    T --> GEO[LocationIQ<br/>endereços e POIs]
    G --> LLM[Amazon Bedrock]
    G --> PG[(PostgreSQL<br/>checkpoints e sessões)]
    G -. traces .-> LF[Langfuse Cloud]
```

Um monólito modular: um único serviço de backend, um frontend e um banco.

## O grafo de IA

Cada nó é uma função sobre um estado compartilhado (`backend/app/graphs/assistente.py`). **Só os nós marcados usam LLM.**

```mermaid
flowchart TD
    S([Mensagem]) --> C[conversar<br/>LLM]
    C -- só conversa --> RG
    C -- pede uma ferramenta --> F[ferramentas]
    F -- estação, linha, status<br/>ou falta informação --> C
    F -- origem e destino certos --> RP[planejar]
    RP -- achou --> FC[tarifar]
    RP -- sem caminho --> RG
    FC --> RV[validar]
    RV --> RG[responder<br/>LLM só para trajeto]
    RG --> E([Resposta])
```

| Nó | Usa LLM? | Responsabilidade |
|---|---|---|
| `conversar` | Sim | Fala com a pessoa e escolhe a ferramenta; o texto livre é conferido por código |
| `ferramentas` | Não | Executa o pedido: guarda origem, destino e perfil, resolve nomes, consulta estação, linha e status |
| `planejar` | Não | Dijkstra no grafo montado do GTFS e da camada curada |
| `tarifar` | Não | Tarifa e integração a partir da tabela datada |
| `validar` | Não | Confere cada etapa e baldeação contra o feed; reprovou, não responde a rota (ADR-013) |
| `responder` | Sim, para trajetos | Redige as instruções; o código confere o texto e acrescenta tempo, tarifa, avisos e fontes |

Em geral são uma ou duas chamadas de LLM por mensagem; uma fala recusada na conferência ganha uma segunda tentativa, e a IA pede ferramenta no máximo 3 vezes por mensagem. Se a IA falhar na redação, o trajeto sai com o texto montado por código. A memória da conversa fica em processo por enquanto (ADR-014).

## Dados

- **Base única (ADR-011):** GTFS da SPTrans, com ônibus, metrô e trem. Exige cadastro e login; termos de uso a confirmar. Fica em `datasets/raw/`, fora do Git.
- **Camada curada:** em `datasets/`, corrige o que o feed não tem: nomes alternativos, baldeações a pé com tempo e lacunas apontadas pela conferência.
- **Roteamento:** grafo NetworkX construído a partir do GTFS mais a camada curada. O feed usa horários por frequência, então o tempo é uma média derivada do intervalo entre viagens, sem horário exato de partida. Em metrô e trem, o tempo de viagem é estimado pela distância do traçado e pela velocidade comercial (ADR-012).
- **Plano B:** se os termos de uso bloquearem o GTFS, volta o dataset curado para metrô e trem (ADR-005) e ônibus viram lacuna declarada.
- **Tarifas:** `datasets/tarifas.json`, com data e fonte por valor.
- **Dados brutos de terceiros** ficam fora do Git (`datasets/raw/`).

## Observabilidade e avaliação

- Cada mensagem gera um trace no Langfuse; a conversa é a sessão. A raiz (`responder-mensagem`) leva só a pergunta e a resposta; abaixo vêm o grafo e um span por nó, com tokens, latência, custo e versão do prompt. Na exportação, uma máscara por padrões troca e-mail, telefone, CPF, CEP e logradouros nos atributos de todos os spans (`backend/app/observabilidade.py`). Ela não reconhece nomes de pessoas nem endereços escritos sem "rua", "avenida" etc., e não alcança nomes e eventos de span: por isso o erro é registrado na raiz só pelo tipo.
- A chamada ao Bedrock tem limite de 20 s por tentativa e até 3 tentativas.
- **Avaliação determinística:** existência de estações e linhas, validade das conexões, coerência de sentidos, precisão das tarifas.
- **LLM-as-a-Judge:** clareza, relevância, completude, contextualização, fundamentação e facilidade para iniciantes.
- Dataset de avaliação em `datasets/avaliacao/`, com cenários simples, com baldeação, ambíguos, estações inexistentes e falha de fonte.

## Estrutura do repositório

```
como-usar-sp/
├── backend/          FastAPI, grafo, ferramentas, avaliações
├── frontend/         Next.js
├── datasets/         camada curada, tarifas e avaliação (GTFS bruto em raw/, fora do Git)
├── docs/             arquitetura, decisões e fontes de dados
├── infra/            reservado para a v2
├── build-in-public/  posts do projeto (texto e prints)
├── .github/workflows CI
└── docker-compose.yml
```

## O que ficou de fora do MVP

Aplicativo mobile, GPS em tempo real, navegação curva a curva, compra de passagens, microsserviços, Kubernetes, Terraform, Redis e OpenTelemetry. Detalhes no [README](../README.md).
