# Como Usar SP

Leitura padrão de qualquer agente (Claude, Codex, Haiku) antes de trabalhar neste repositório. Aqui está **o que** é o projeto e as regras fixas. O **como fazer** cada tarefa está nas skills em `.claude/skills/`.

> São Paulo pode ser complexa. Chegar ao seu destino não precisa ser.

## O projeto

Assistente conversacional que explica como se locomover por São Paulo de transporte público. Em vez de só mostrar um mapa, conta o caminho em linguagem simples e aceita perguntas de continuação sem repetir o contexto.

- **Público:** quem não conhece o transporte de SP, moradores da região metropolitana, turistas, estudantes em trajetos novos.
- **MVP em 7 dias**, de 30/11/2026 a 06/12/2026, feito em público (**Build in Public**, posts no LinkedIn).
- **Objetivo paralelo:** demonstrar engenharia de IA de ponta a ponta (orquestração, observabilidade, avaliação, dados, cloud). A decisão técnica e o registro dela importam tanto quanto a funcionalidade.

## O que o MVP faz

1. Conversa com respostas em streaming.
2. Identifica origem e destino.
3. Consulta estações e linhas.
4. Planeja trajetos, com baldeações.
5. Estima custo (determinístico) e tempo.
6. Sugere e compara alternativas.
7. Dá instruções detalhadas de deslocamento.
8. Mantém o contexto da conversa.
9. Mostra as fontes usadas.

Uma resposta completa traz: embarque, linha e sentido, baldeações, desembarque, orientação até o destino, custo, tempo, alternativas e fontes.

**Cobertura (decisões de 30/11/2026, ADR-005 e ADR-011):** metrô, trem e ônibus. A **base única é o GTFS da SPTrans**, que traz os três modais (validado: 1.351 rotas de ônibus, 7 de trem, 9 de metrô). Uma **camada curada por nós** corrige o que o feed não tem: nomes alternativos, baldeações a pé e lacunas. O GTFS exige login e seus termos de uso **não foram confirmados**. Plano B se bloquear: dataset curado para metrô e trem, e ônibus viram **lacuna declarada** com aviso ao usuário.

## Regras que não se negociam

**Produto**
- **Nunca inventar dado de transporte.** Estação, linha, sentido, baldeação e tarifa vêm de dados consultados. Sem dado, o assistente diz que não sabe.
- **Tarifa nunca é calculada pela LLM.** É código determinístico com tabela datada.
- Não há feed de status operacional: nunca afirmar que uma linha está funcionando ou parada.
- O roteamento usa tempos médios, não horário exato. A resposta deixa isso claro.
- Tom próximo e acessível. Nada corporativo nem futurista.

**Engenharia**
- Código determinístico antes de LLM. Só o agente da conversa, o Response Generator e o Quality Evaluator usam LLM; dados vêm das ferramentas (ADR-017).
- Monorepo, monólito modular. Sem microsserviços.
- Python 3.12 no container (a máquina tem 3.14, não usar localmente).
- Dados brutos de terceiros ficam em `datasets/raw/`, fora do Git.
- Dados pessoais e endereços são mascarados antes de ir para o Langfuse.

**Processo**
- **Todo agente aparece no Maestri.** Não delegar com subagentes internos invisíveis.
- **Nada vai para o GitHub sem o ok explícito do usuário.** O repositório é público.
- **Nunca commitar segredos.** Chaves ficam no `.env`, que é ignorado.
- Fato crítico vindo de pesquisa de agente (tarifa, licença, endereço) é conferido em fonte independente antes de virar decisão.
- Decisão já tomada não é rediscutida. Mudar escopo exige o usuário e registro.

## Fora do escopo do MVP

Aplicativo mobile, GPS em tempo real, navegação curva a curva, compra de passagens, previsão de lotação, cobertura garantida de toda a região metropolitana, autenticação avançada, microsserviços, Kubernetes, Terraform, Redis, OpenTelemetry. Terraform, Redis e OpenTelemetry são candidatos à v2. **Antes de aceitar algo dessa lista, pare e pergunte.**

## Critérios de conclusão do MVP

Aplicação web publicada; backend FastAPI; orquestração LangGraph; integração com Bedrock; dados reais de transporte dentro da cobertura; instruções geradas e validadas; Langfuse integrado; dataset de avaliação; testes automatizados e tratamento de falhas; repositório documentado; vídeo demonstrativo.

## Cronograma

| Dia | Data | Foco | Pronto quando (proposto) |
|---|---|---|---|
| 1 | 30/11 | Discovery, arquitetura, repositório, harness | Docs e decisões publicados; skills aprovadas |
| 2 | 01/12 | Backend e dados | FastAPI no ar; GTFS ingerido e validado (ônibus, metrô e trem) ou lacuna declarada; camada curada com nomes alternativos e baldeações; um trajeto validado |
| 3 | 02/12 | Engenharia de IA | Grafo rodando; Bedrock integrado; primeiro trace no Langfuse |
| 4 | 03/12 | Observabilidade e avaliação | Dataset de avaliação; testes determinísticos e judge rodando; análise de custo e latência |
| 5 | 04/12 | Frontend | Chat com streaming e rotas, integrado à API |
| 6 | 05/12 | Testes e infra | Pytest verde; Docker; CI; deploy na AWS |
| 7 | 06/12 | Lançamento | Correções, docs, métricas, vídeo, publicação |

As datas da tabela são o plano original. Situação em 04/12: Dias 1 a 3 concluídos. Plano revisto: 05/12, tela de chat e avaliação pequena; 06/12, Docker, CI, deploy e lançamento.

## Stack

Backend Python, FastAPI, Pydantic · Frontend TypeScript, Next.js, React, Tailwind, shadcn/ui · IA LangGraph, LangChain, Amazon Bedrock · Observabilidade Langfuse Cloud · Rotas NetworkX · Banco PostgreSQL em Docker · Testes Pytest, Vitest · Infra Docker Compose, AWS, GitHub Actions. Streaming por SSE.

## Identidade visual

Ilustrações à mão, texturas de grafite e lápis de cor, elementos de mapa de transporte, referências arquitetônicas de SP. Paleta: preto `#202024`, vermelho `#CC0000`, branco `#FFFFFF`, amarelo `#FFD700`, azul `#263C89`, papel `#F5EDE2`.

## Onde está cada coisa

- `README.md`: apresentação pública, decisões e cronograma.
- `docs/arquitetura.md`, `docs/decisoes.md`, `docs/fontes-de-dados.md`.
- `datasets/`: dados curados, tarifas e avaliação.
- `build-in-public/`: rascunhos de posts (agente Pena).
- `.claude/skills/`: procedimentos.

## Skills (procedimentos)

| Skill | Use quando |
|---|---|
| `delegar-no-maestri` | Passar trabalho a outro agente |
| `registrar-decisao` | Tomar ou mudar uma decisão técnica |
| `curar-dataset-transporte` | Adicionar ou corrigir a camada curada (nomes alternativos, baldeações, lacunas) |
| `atualizar-tarifas` | Mudar a tabela de tarifas ou regras de integração |
| `ingerir-gtfs-sptrans` | Baixar, validar e carregar o GTFS (ônibus, metrô e trem) |
| `criar-no-do-grafo` | Criar ou alterar um nó do LangGraph |
| `usar-langgraph` | Escrever, depurar ou explicar grafo, memória, falhas e streaming |
| `usar-langchain-bedrock` | Mexer em chamada de LLM, modelo, erro de acesso ou conexão com a AWS |
| `usar-langfuse` | Trace, máscara, custo, latência ou experimento |
| `langfuse` | Skill oficial do Langfuse: consultar dados, auditar traces, datasets e avaliadores |
| `usar-nextjs` | Escrever, depurar ou explicar qualquer coisa em `frontend/` |
| `avaliar-qualidade` | Adicionar cenário de avaliação ou rodar avaliações |
| `relatar-no-linkedin` | Acontecer mudança significativa que vira post |
| `validar-antes-de-publicar` | Antes de qualquer push ou publicação |
| `fechar-o-dia` | Terminar um dia do cronograma |
| `design-de-posts` | Criar, refazer ou revisar a imagem de um post (lettering a lápis, diagramas) |
| `publicar-blog` | O dono pedir para subir ou atualizar o blog no Netlify |

## Agentes no Maestri

Maestro (Claude): coordena, decide, revisa e integra. Farol, Trilho e Bússola (Claude Haiku): pesquisa e tarefas delimitadas. Pena (Codex): só relata mudanças em `build-in-public/`. Traço (Codex): design dos posts e lettering. Mural (Codex): estrutura do blog, em repositório separado. Bolso (Codex): versão mobile do blog.

**Regra: tudo que for design usa Codex.** Design de post, lettering, identidade visual, layout, animação visual e versão mobile ficam com agentes Codex, nunca com Claude. O Maestro revisa e decide, mas não executa o design.
