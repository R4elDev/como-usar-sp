# Decisões de arquitetura

Registro curto de cada decisão: contexto, escolha, consequências e o que faria mudar de ideia. Datas em formato dia/mês/ano.

## ADR-001 — Monorepo

- **Data:** 30/11/2026
- **Contexto:** frontend (Next.js) e backend (FastAPI) compartilham um contrato de API que muda várias vezes por dia durante o MVP.
- **Decisão:** um único repositório com `backend/` e `frontend/`.
- **Consequências:** uma mudança de contrato é um commit e um PR. Um único README e um único CI (com dois jobs). Deploy independente continua possível filtrando por caminho nos workflows.
- **Revisitar se:** surgir um time separado para cada lado ou necessidade de ciclos de release independentes.

## ADR-002 — Monólito modular, sem microsserviços

- **Data:** 30/11/2026
- **Contexto:** prazo de 7 dias, um desenvolvedor e tráfego inicial próximo de zero. O grafo de IA já faz várias chamadas de LLM por pergunta.
- **Decisão:** um único serviço FastAPI, com módulos bem separados (`agents`, `graphs`, `tools`, `services`, `integrations`).
- **Consequências:** sem rede, autenticação e tracing distribuídos entre serviços; sem saltos de rede somando latência ao grafo. As fronteiras entre módulos já existem, o que facilita separar um deles depois.
- **Revisitar se:** um módulo precisar escalar de forma independente (por exemplo, roteamento) ou tiver ciclo de vida próprio.

## ADR-003 — Postgres em Docker

- **Data:** 30/11/2026
- **Contexto:** o LangGraph precisa de persistência para checkpointing e continuidade da conversa; o app guarda também sessões e dados curados.
- **Decisão:** PostgreSQL 17 rodando via Docker Compose, com porta exposta só em `127.0.0.1`.
- **Consequências:** ambiente local idêntico ao de produção; sem instalar banco na máquina. Credenciais vêm do `.env`.
- **Revisitar se:** o deploy na AWS pedir um banco gerenciado (RDS), o que só muda a `DATABASE_URL`.

## ADR-004 — Langfuse Cloud em vez de self-host

- **Data:** 30/11/2026
- **Contexto:** hospedar o Langfuse exige vários serviços adicionais, pesando no Docker e no prazo.
- **Decisão:** usar o Langfuse Cloud no plano gratuito, integrado desde o primeiro fluxo funcional.
- **Consequências:** observabilidade no Dia 3 sem infraestrutura extra. Dados pessoais e endereços precisam ser mascarados antes de enviar traces.
- **Revisitar se:** surgir exigência de dados dentro da nossa infraestrutura (v2).

## ADR-005 — Dataset curado para metrô e trem, GTFS da SPTrans para ônibus

- **Data:** 30/11/2026 (cobertura ampliada para incluir ônibus no mesmo dia)
- **Contexto:** não foi encontrado GTFS oficial de metrô e CPTM/ViaMobilidade (ver `fontes-de-dados.md`). O GTFS da SPTrans é a única base oficial de ônibus encontrada, mas exige login e tem termos de uso não confirmados.
- **Decisão:** o MVP cobre **metrô, trem e ônibus**. A rede metroferroviária vira um **dataset curado por nós**, com estações, linhas, sentidos, conexões, tempos médios e aliases de nomes. Os ônibus entram pelo GTFS da SPTrans. O roteamento usa um grafo NetworkX sobre as duas bases.
- **Consequências:** o Route Validator confere cada resposta contra os dados. O escopo é maior, então o Dia 2 concentra o risco do prazo. Se o acesso ao GTFS ou seus termos bloquearem o uso, os ônibus ficam como lacuna declarada e o assistente avisa em vez de inventar.
- **Revisitar se:** surgir GTFS oficial de metrô e trem, ou se o GTFS da SPTrans se mostrar inviável no prazo.

## ADR-006 — Tarifas calculadas por código determinístico

- **Data:** 30/11/2026
- **Contexto:** um erro de valor é fácil de cometer e fácil de o usuário perceber. LLMs erram aritmética e regras com janelas de tempo.
- **Decisão:** o Fare Calculator é código puro, alimentado por `datasets/tarifas.json`, com data e fonte em cada valor. A LLM nunca calcula tarifa; ela só explica o resultado.
- **Consequências:** testável com Pytest; auditável. A tabela precisa ser atualizada a cada reajuste (normalmente em janeiro).

## ADR-007 — Geocodificação: índice próprio de estações primeiro, LocationIQ para o resto

- **Data:** 30/11/2026
- **Contexto:** o Nominatim público proíbe autocomplete e limita a 1 req/s; a maior parte das perguntas cita estações.
- **Decisão:** resolver estações pelo dataset curado (com aliases). Usar LocationIQ (plano gratuito) apenas para endereços e pontos de interesse, com cache dentro do limite de 48 h dos termos.
- **Consequências:** poucas chamadas externas e menor latência. Atribuição ao LocationIQ e ao OSM visível na interface.

## ADR-008 — Nós do grafo sem LLM sempre que possível

- **Data:** 30/11/2026
- **Contexto:** o briefing pede priorizar código determinístico.
- **Decisão:** usam LLM apenas o Intent Analyzer e o Response Generator (e o Quality Evaluator, de forma assíncrona). Route Planner, Fare Calculator, Transport Information e Route Validator são código.
- **Consequências:** menor custo e latência, e respostas fundamentadas em dados.

## ADR-009 — Streaming por SSE

- **Data:** 30/11/2026
- **Decisão:** respostas em streaming por Server-Sent Events. Basta uma direção (servidor para cliente), funciona com FastAPI e Next.js sem biblioteca extra e se reconecta sozinho.

## ADR-010 — Python do backend fixado em container

- **Data:** 30/11/2026
- **Contexto:** a máquina de desenvolvimento tem Python 3.14, versão muito recente para o ecossistema LangChain/LangGraph.
- **Decisão:** fixar uma versão estável (3.12) no `Dockerfile` do backend e no CI, e rodar o backend pelo Docker.
- **Consequências:** ambiente reproduzível, independente do Python instalado na máquina.
