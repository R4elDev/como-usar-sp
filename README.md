# Como Usar SP

> São Paulo pode ser complexa. Chegar ao seu destino não precisa ser.

Um assistente conversacional que explica como se locomover por São Paulo de transporte público. Em vez de só mostrar um mapa, ele conta o caminho: onde embarcar, qual linha e sentido, onde baldear, quanto custa e quanto tempo leva. Você pode continuar perguntando sem repetir o contexto.

Projeto de 7 dias, feito em público (**Build in Public**). Cada etapa é registrada em [`build-in-public/`](build-in-public/) e compartilhada no LinkedIn.

**Status:** Dia 3 concluído em 04/12/2026 (IA). O grafo LangGraph conversa no terminal usando o Amazon Bedrock (Nova 2 Lite), e cada mensagem vira um trace no Langfuse. A API planeja trajetos entre estações de metrô e trem, com baldeações, tempo estimado e tarifa. Ainda não há tela, nem conjunto de avaliação, nem deploy.

## Por que existe

O desenvolvedor teve dificuldade para se locomover pela cidade, e isso afeta quem não conhece bem a rede: turistas, estudantes, quem acabou de se mudar. O projeto também é um laboratório para aplicar engenharia de IA de ponta a ponta: orquestração de agentes, observabilidade, avaliação, dados e cloud.

## Exemplo

> "Estou na estação Jardim Silveira e preciso chegar à FIAP Paulista. Nunca fiz esse caminho. Como faço?"

A resposta traz estação de embarque, linha e sentido, baldeações, estação de desembarque, orientação até o destino, custo, tempo, alternativas e as fontes usadas.

## Arquitetura em uma página

Monorepo, **monólito modular**: um frontend Next.js, um backend FastAPI e um PostgreSQL em Docker. A inteligência é um grafo LangGraph em que **só o que precisa de linguagem usa LLM**; rotas, tarifas e validação são código.

```mermaid
flowchart LR
    U[Usuário] --> F[Next.js]
    F -- SSE --> A[FastAPI]
    A --> G[Grafo LangGraph]
    G --> T[Ferramentas determinísticas]
    T --> D[(GTFS + camada curada)]
    G --> LLM[Amazon Bedrock]
    G --> PG[(PostgreSQL)]
    G -. traces .-> LF[Langfuse]
```

Detalhes em [`docs/arquitetura.md`](docs/arquitetura.md).

## Decisões e motivos

| Decisão | Por quê |
|---|---|
| **Monorepo** | Front e back compartilham um contrato de API que muda toda hora; um commit só, um CI, um README. |
| **Monólito modular** | Um desenvolvedor, 7 dias e tráfego inicial perto de zero. Microsserviços trariam rede, autenticação e tracing distribuído sem nenhum ganho. As fronteiras entre módulos já existem para separar depois. |
| **Postgres em Docker** | Guarda o checkpoint do LangGraph e as sessões. Ambiente local igual ao de produção. |
| **Langfuse Cloud** | Observabilidade no Dia 3 sem hospedar vários serviços extras. |
| **GTFS da SPTrans como base única** | O feed oficial traz ônibus, metrô e trem (validamos 1.351 rotas de ônibus, 7 de trem e 9 de metrô). Uma camada curada por nós cobre o que falta: nomes alternativos e baldeações a pé. Exige login, e os termos de uso ainda precisam ser confirmados. |
| **Tempo em trilhos pela distância** | O feed declara o mesmo tempo para qualquer trecho de metrô e trem. Estimamos por distância e velocidade comercial, com a fonte de cada valor. |
| **Tarifas em código, não na LLM** | LLMs erram regras de integração e aritmética. O cálculo é determinístico, testado e datado. |
| **Amazon Nova 2 Lite** | É o modelo que respondeu no Bedrock dentro do prazo. Preço e qualidade ainda serão medidos. |
| **Texto da IA conferido por código** | Rota reprovada não é recalculada (o cálculo é determinístico); texto que cita o que não está nos dados é trocado por um texto pronto. A conferência não pega tudo. |
| **Memória em processo, por enquanto** | Basta para o desenvolvimento; a conversa se perde ao reiniciar. O Postgres entra com o Docker. |
| **Estações antes do geocoder** | A maioria das perguntas cita estações; o geocodificador (LocationIQ) fica para endereços e pontos de interesse. |
| **Python 3.12 fixado em container** | Reprodutibilidade, independente do Python da máquina. |

Registro completo, com contexto e o que faria mudar cada decisão, em [`docs/decisoes.md`](docs/decisoes.md). Pesquisa de fontes em [`docs/fontes-de-dados.md`](docs/fontes-de-dados.md).

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Frontend | TypeScript, Next.js, React, Tailwind CSS, shadcn/ui |
| IA | LangGraph, LangChain, Amazon Bedrock |
| Observabilidade | Langfuse Cloud |
| Grafo de rotas | NetworkX |
| Banco | PostgreSQL (Docker) |
| Testes | Pytest, Vitest |
| Infra | Docker Compose, AWS, GitHub Actions |

## Cronograma

Início em **30/11/2026**.

| Dia | Data | Objetivo | Entrega |
|---|---|---|---|
| 1 | seg 30/11 | Discovery e arquitetura | Fontes de dados mapeadas, arquitetura e decisões, repositório criado |
| 2 | ter 01/12 | Backend e dados | FastAPI, schemas Pydantic, ingestão e validação do GTFS (ônibus, metrô e trem), camada curada de correções, ferramentas de transporte, primeiro trajeto validado |
| 3 | qua 02/12 | Engenharia de IA | Bedrock, grafo LangGraph, estados, nós, fluxos condicionais, Langfuse inicial |
| 4 | qui 03/12 | Observabilidade e avaliação | Traces refinados, custo e latência, dataset de avaliação, testes determinísticos, LLM-as-a-Judge |
| 5 | sex 04/12 | Frontend | Next.js, design system, chat com streaming, exibição das rotas |
| 6 | sáb 05/12 | Testes e infraestrutura | Pytest, integração, tratamento de falhas, Docker, CI/CD, deploy na AWS |
| 7 | dom 06/12 | Lançamento | Correções finais, documentação, métricas de avaliação, vídeo de demonstração, publicação |

O cronograma pode mudar. Mudanças relevantes serão registradas em `build-in-public/`. Em 02/12 o projeto estava um dia atrás: o Dia 2 foi concluído nessa data. O Dia 3 terminou em 04/12, dois dias depois do previsto, em parte por bloqueio de acesso ao modelo na AWS. Plano revisto: em 05/12, tela de chat e um conjunto pequeno de avaliação; em 06/12, Docker, CI, deploy, vídeo e publicação. Observabilidade completa e judge podem ficar reduzidos.

## Como rodar

**Com Docker** (site, API e banco sobem juntos; precisa do Docker Desktop):

```bash
cp .env.example .env            # opcional: chaves da AWS, Langfuse etc.
docker compose up -d --build
```

- Site: `http://127.0.0.1:3000`. API: `http://127.0.0.1:8000/docs`. As portas só respondem na própria máquina.
- O `.env` é opcional: sem ele, a API sobe, mas a conversa com IA fica indisponível.
- A conversa com IA usa o perfil AWS `como-usar-sp`, lido da pasta `~/.aws` da sua máquina (montada só leitura, exceto `login/`, onde o token temporário é renovado). Entre antes com `aws login --profile como-usar-sp`.
- O GTFS da SPTrans fica em `datasets/raw/_sptrans_gtfs/` e é montado na API como somente leitura. Sem ele, as consultas respondem 503.
- Ver o estado: `docker compose ps`. Logs: `docker compose logs -f api web`. Parar: `docker compose down`.

**Sem Docker**, para desenvolver:

**API** (precisa do [uv](https://docs.astral.sh/uv/); ele baixa o Python 3.12 sozinho):

```bash
cd backend
uv run uvicorn app.main:app --port 8000
```

Documentação interativa em `http://127.0.0.1:8000/docs`. O GTFS da SPTrans não vem no repositório: baixe no portal de desenvolvedores e extraia em `datasets/raw/_sptrans_gtfs/`. Sem ele, a API sobe, mas as consultas respondem 503.

| Rota | O que faz |
|---|---|
| `POST /conversa` | Pergunta em texto livre, com memória (precisa do Bedrock no `.env`) |
| `POST /conversa/stream` | A mesma conversa em eventos (SSE): andamento, trajeto e resposta |
| `GET /trajeto?origem=&destino=&perfil=` | Caminho, baldeações, tempo estimado e tarifa |
| `GET /linhas` | Linhas de metrô e trem |
| `GET /linhas/{linha}/estacoes` | Estações de uma linha, em ordem |
| `GET /estacoes/{nome}` | Linhas e ligações a pé de uma estação |

**Site** (precisa de Node 24 ou mais novo), com a API no ar em outra janela:

```bash
cd frontend
npm install
npm run dev
```

Abra `http://localhost:3000`. O endereço da API pode ser trocado pela variável `BACKEND_URL` (padrão `http://127.0.0.1:8000`).

**Ver o cálculo no terminal, etapa por etapa:** `cd backend && uv run python demo.py "Vila Madalena" "Sé"` (precisa do GTFS).

**Conversar pelo grafo de IA, vendo cada nó:** `cd backend && uv run python conversar.py`. Precisa de `AWS_REGION` e `BEDROCK_MODEL_ID` no `.env` e de credenciais AWS configuradas na máquina. Com `--simulado` roda sem IA (só entende "de X para Y"). Com as chaves do Langfuse no `.env`, cada conversa vira um trace.

**Testes:** `cd backend && uv run pytest` (usam um feed sintético, não precisam do GTFS).

**Banco** (ainda não usado pelo backend, ver ADR-014):

```bash
cp .env.example .env
docker compose up -d db
```

## Fora do escopo do MVP

Aplicativo mobile, GPS em tempo real, navegação curva a curva, compra de passagens, previsão de lotação, cobertura garantida de toda a região metropolitana, autenticação avançada, microsserviços, Kubernetes, Terraform, Redis e OpenTelemetry. Ficam para versões posteriores.

## Limitações conhecidas

- A cobertura do MVP é de **metrô, trem e ônibus**, todos a partir do GTFS da SPTrans, mais uma camada curada por nós. Os termos de uso do GTFS ainda não foram confirmados. Se bloquearem o uso, voltamos ao plano B (dataset curado para metrô e trem) e os ônibus ficam como lacuna declarada, e o assistente avisa em vez de inventar.
- Não há feed oficial de status operacional: o assistente não sabe se uma linha está parada e avisa isso.
- O roteamento usa tempos médios, não o horário exato de partida. Em metrô e trem o tempo é estimado pela distância; os tempos de baldeação a pé são estimativas.
- A busca por texto reconhece estações de metrô e trem, ainda não pontos de ônibus.
- Quando não conseguimos confirmar o total da tarifa, a resposta diz isso em vez de chutar. Veja [`docs/validacao-trajetos.md`](docs/validacao-trajetos.md).
- Tarifas refletem a tabela oficial de 06/01/2026 e mudam todo ano.

## Build in Public

Os posts ficam em [`build-in-public/posts/`](build-in-public/posts/), cada um em uma subpasta com o texto e os prints.

## Licença

A definir.
