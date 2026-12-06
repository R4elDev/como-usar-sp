# Como Usar SP

> São Paulo pode ser complexa. Chegar ao seu destino não precisa ser.

Um assistente conversacional que explica como se locomover por São Paulo de metrô e trem. Em vez de só mostrar um mapa, ele conversa: pergunta de onde você sai e para onde vai, e conta o caminho (onde embarcar, qual linha e sentido, onde baldear, quanto custa e quanto tempo leva). Você pode continuar perguntando sem repetir o contexto, e pode falar um **lugar** (uma loja, um museu) em vez de uma estação: ele acha o lugar no mapa e leva você à estação mais próxima.

**Experimente:** <https://como-usar-sp.vercel.app> (limite de 10 mensagens por visitante, para o projeto não sair caro).

Projeto de 7 dias (30/11 a 06/12/2026), feito em público (**Build in Public**). Cada etapa é registrada em [`build-in-public/`](build-in-public/) e compartilhada no LinkedIn.

## Por que existe

O desenvolvedor teve dificuldade para se locomover pela cidade, e isso afeta quem não conhece bem a rede: turistas, estudantes, quem acabou de se mudar. O projeto também é um laboratório para aplicar engenharia de IA de ponta a ponta: orquestração com agentes e ferramentas, observabilidade, avaliação, dados e cloud.

## Exemplo

> "Estou na estação Jardim Silveira e preciso ir ao Mercado Municipal. Nunca fiz esse caminho."

O assistente acha o Mercado Municipal no mapa (mostrando o endereço que encontrou, para você conferir), escolhe a estação mais próxima, monta o caminho com linhas, sentidos e baldeações, e informa tempo e tarifa. Se faltar uma informação (a origem, por exemplo), ele pergunta.

## Como funciona

Monorepo, **monólito modular**: um site Next.js e uma API FastAPI. A inteligência é um grafo LangGraph em que **a IA conversa e escolhe ferramentas, mas rota, tarifa e fatos de transporte vêm sempre de código**.

```mermaid
flowchart LR
    U[Pessoa] --> F[Site Next.js]
    F -- SSE --> A[API FastAPI]
    A --> G

    subgraph G [Grafo LangGraph]
        direction LR
        C[conversar] <--> FE[ferramentas]
        FE --> P[planejar] --> T[tarifar] --> V[validar] --> R[responder]
    end

    FE --> D[(GTFS da SPTrans + camada curada)]
    FE -. lugares .-> OSM[OpenStreetMap]
    C --> LLM[Amazon Bedrock]
    C --> J{{Juiz LLM}}
    G -. traces .-> LF[Langfuse]
```

1. **conversar:** a IA lê a mensagem e responde ou chama uma ferramenta (`planejar_trajeto`, `consultar_estacao`, `estacoes_da_linha`, `status_das_linhas`).
2. **planejar, tarifar, validar:** código puro. Menor caminho em um grafo de estações (NetworkX), tarifa por tabela oficial, e conferência de que o trajeto existe.
3. **Antes de a resposta sair:** regras em código e depois um **juiz (outra chamada de LLM)** conferem se ela faz sentido para o que a pessoa disse e se tem fonte nos dados. Se reprovar, tenta uma vez de novo; se o juiz estiver fora do ar, a resposta não é enviada.
4. **Langfuse:** cada mensagem vira um trace, com latência e custo por passo. Dados pessoais são mascarados antes do envio.

Detalhes em [`docs/arquitetura.md`](docs/arquitetura.md).

## Decisões e motivos

| Decisão | Por quê |
|---|---|
| **Monorepo e monólito modular** | Um desenvolvedor, 7 dias, tráfego perto de zero. Microsserviços trariam rede e tracing distribuído sem ganho. |
| **A IA conduz a conversa, o código decide os fatos** | Respostas por formulário ou opções não são conversa. Mas LLMs erram regras e contas: rota, tarifa e conferência são determinísticas e testadas (ADR-017). |
| **Fala livre conferida por regras e por um juiz** | A conversa livre podia citar estações inexistentes ou inventar regras. Regras em código barram o que dá para checar; o juiz confere o sentido e as fontes (ADR-018). |
| **GTFS da SPTrans como base única** | O feed oficial traz ônibus, metrô e trem (validamos 1.351 rotas de ônibus, 7 de trem e 9 de metrô). Uma camada curada por nós cobre o que falta: nomes alternativos e baldeações a pé. Exige login, e os termos de uso ainda precisam ser confirmados. |
| **Tempo em trilhos pela distância** | O feed declara o mesmo tempo para qualquer trecho de metrô e trem. Estimamos por distância e velocidade comercial, com a fonte de cada valor. |
| **Tarifas em código, não na LLM** | LLMs erram regras de integração e aritmética. O cálculo é determinístico, testado e datado. |
| **Lugares pelo OpenStreetMap** | O destino quase nunca é uma estação. O texto do lugar vai ao serviço Nominatim, limitado à Grande São Paulo; a resposta mostra o endereço achado, porque o mapa pode errar (ADR-019). |
| **Amazon Nova 2 Lite** | Respondeu no Bedrock dentro do prazo. Preço e qualidade ainda serão medidos. |
| **Vercel no MVP, memória da conversa no navegador** | Hospedagem sem estado pode atender cada mensagem em uma cópia diferente. A memória viaja assinada (HMAC) com a resposta (ADR-020). |
| **Langfuse Cloud** | Observabilidade sem hospedar vários serviços extras. |

Registro completo, com contexto e o que faria mudar cada decisão, em [`docs/decisoes.md`](docs/decisoes.md). Pesquisa de fontes em [`docs/fontes-de-dados.md`](docs/fontes-de-dados.md).

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic |
| Site | TypeScript, Next.js, React, Tailwind CSS |
| IA | LangGraph, LangChain, Amazon Bedrock (Nova 2 Lite) |
| Observabilidade | Langfuse Cloud |
| Grafo de rotas | NetworkX |
| Dados | GTFS da SPTrans, OpenStreetMap (Nominatim) |
| Testes | Pytest, Vitest |
| Infra | Docker Compose (local), Vercel (no ar) |

## Cronograma

Início em **30/11/2026**.

| Dia | Data | Objetivo | Entrega |
|---|---|---|---|
| 1 | seg 30/11 | Discovery e arquitetura | Fontes de dados mapeadas, arquitetura e decisões, repositório criado |
| 2 | ter 01/12 | Backend e dados | FastAPI, schemas Pydantic, ingestão e validação do GTFS, camada curada, ferramentas de transporte, primeiro trajeto validado |
| 3 | qua 02/12 | Engenharia de IA | Bedrock, grafo LangGraph, Langfuse inicial (concluído em 04/12) |
| 4 | qui 03/12 | Observabilidade e avaliação | Traces, conjunto de avaliação, testes determinísticos, LLM-as-a-Judge calibrado |
| 5 | sex 04/12 | Frontend | Site em Next.js, chat com streaming, cartão de trajeto |
| 6 | sáb 05/12 | Agente e deploy | Agente com ferramentas, juiz antes de cada resposta, lugares, Docker, publicação na Vercel |
| 7 | dom 06/12 | Lançamento | Acesso à AWS em produção, limite de uso, ajustes de mobile, documentação |

O cronograma escorregou em alguns pontos (o Dia 3 terminou dois dias depois do previsto, em parte por bloqueio de acesso ao modelo na AWS). **Não foi feito:** CI (GitHub Actions) e uso do banco pela API.

## Como rodar

O GTFS da SPTrans **não vem no repositório** (licença não confirmada para redistribuir). Cadastre-se no [portal de desenvolvedores da SPTrans](https://www.sptrans.com.br/desenvolvedores/), baixe o GTFS e extraia em `datasets/raw/_sptrans_gtfs/`. Sem ele, a API sobe, mas as consultas respondem 503.

### Com Docker

Site, API e banco sobem juntos. Precisa do Docker Desktop.

```bash
git clone https://github.com/R4elDev/como-usar-sp.git
cd como-usar-sp
cp .env.example .env
# edite o .env (veja abaixo) e coloque o GTFS em datasets/raw/_sptrans_gtfs/
docker compose up -d --build
```

- Site: <http://127.0.0.1:3000>. API: <http://127.0.0.1:8000/docs>. As portas só respondem na própria máquina.
- **Para a conversa com IA**, você precisa de acesso ao Amazon Bedrock com o modelo Nova 2 Lite habilitado. No `.env`, preencha `AWS_REGION`, `BEDROCK_MODEL_ID` e uma das opções:
  - `BEDROCK_API_KEY`: chave de API do Bedrock, criada no console da AWS (a mais simples; vale só para o Bedrock);
  - ou um perfil da AWS no seu computador: o Compose monta a pasta `~/.aws` em modo leitura e usa o perfil `como-usar-sp` (entre antes com `aws login --profile como-usar-sp`).
- Sem essas chaves, a API sobe, mas a conversa com IA fica indisponível.
- Langfuse é opcional: com `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY`, cada conversa vira um trace.
- Estado: `docker compose ps`. Logs: `docker compose logs -f api web`. Parar: `docker compose down`.
- O banco PostgreSQL sobe junto, mas **a API ainda não o usa** (ADR-014).

### Sem Docker, para desenvolver

**API** (precisa do [uv](https://docs.astral.sh/uv/); ele baixa o Python 3.12 sozinho):

```bash
cd backend
uv run uvicorn app.main:app --port 8000
```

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

Abra <http://localhost:3000>. O endereço da API pode ser trocado por `BACKEND_URL` (padrão `http://127.0.0.1:8000`).

**Conversar pelo grafo no terminal, vendo cada nó:** `cd backend && uv run python conversar.py` (precisa das credenciais da AWS; com `--simulado` roda sem IA e só entende "de X para Y").

**Testes:** `cd backend && uv run pytest` (usam um feed sintético, não precisam do GTFS) e `cd frontend && npm test`.

## Avaliação

- **Cenários:** `cd backend && uv run python avaliar.py` roda 16 cenários de conversa e confere o resultado.
- **Juiz:** calibrado contra respostas boas e ruins escritas à mão. O que o juiz ainda deixa passar (por exemplo, trocar origem e destino) está registrado em [`docs/avaliacoes/`](docs/avaliacoes/).

## Fora do escopo do MVP

Aplicativo mobile, GPS em tempo real, navegação curva a curva, compra de passagens, previsão de lotação, cobertura garantida de toda a região metropolitana, autenticação, microsserviços, Kubernetes, Terraform, Redis e OpenTelemetry.

## Limitações conhecidas

- **Metrô e trem apenas.** Os dados de ônibus existem no GTFS, mas o assistente ainda não monta rotas de ônibus.
- **Sem feed oficial de status operacional.** O assistente não sabe se uma linha, estação ou trecho está funcionando, e avisa isso. Linhas recém-inauguradas ou em operação parcial podem aparecer nas rotas sem refletir a realidade do dia.
- O roteamento usa tempos médios, não o horário exato de partida. Em metrô e trem o tempo é estimado pela distância; os tempos de baldeação a pé são estimativas.
- **Lugares:** a distância até a estação é em linha reta, não o caminho a pé, e o mapa pode devolver o lugar errado (por isso o endereço aparece na resposta).
- A conferência da IA (regras e juiz) reduz erros, mas não pega tudo.
- Os termos de uso do GTFS ainda não foram confirmados. Se bloquearem o uso, voltamos a um conjunto curado para metrô e trem.
- Quando não conseguimos confirmar o total da tarifa, a resposta diz isso em vez de chutar ([`docs/validacao-trajetos.md`](docs/validacao-trajetos.md)). Tarifas refletem a tabela oficial de 06/01/2026 e mudam todo ano.
- O limite da conta na AWS (20 chamadas por minuto ao modelo) restringe o uso simultâneo.

## Build in Public

Os posts ficam em [`build-in-public/posts/`](build-in-public/posts/), cada um em uma subpasta com o texto e os prints.

## Licença

A definir.
