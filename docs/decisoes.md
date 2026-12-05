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

- **Status:** parcialmente substituída pela ADR-011 (30/11/2026). A fonte de metrô e trem passa a ser o GTFS da SPTrans; o dataset curado vira camada de correção. O texto abaixo é o registro original.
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

## ADR-011 — GTFS da SPTrans como base única; curadoria vira camada de correção

- **Data:** 30/11/2026
- **Substitui parcialmente:** ADR-005.
- **Contexto:** a ADR-005 partiu da premissa de que não havia dado oficial de metrô e trem. O GTFS da SPTrans foi baixado e validado no mesmo dia e a premissa não se sustentou. O feed traz 1.351 rotas de ônibus, 7 de trem (CPTM L07 a L13) e 9 de metrô (L1 a L6, 15, 17A e 17W), com 22.277 paradas e 2.268 viagens. Foi gerado em 30/11/2026 e o calendário vale até 01/06/2027. A integridade referencial não teve erros. Os horários são por frequência: uma viagem-modelo por rota e sentido, mais intervalos (`headway`) por faixa horária. O feed não tem `transfers.txt`. Termos de uso e licença continuam **não confirmados**.
- **Decisão:** o GTFS da SPTrans é a **base única** de ônibus, metrô e trem. O dataset curado por nós deixa de ser a fonte da rede e vira uma **camada de correção**: nomes alternativos (por exemplo, naming rights), baldeações a pé e seus tempos, e lacunas ou trechos que a conferência contra fonte oficial apontar. O grafo NetworkX é construído a partir do GTFS mais essa camada.
- **Consequências:** o risco do Dia 2 cai muito, porque não é preciso curar a rede inteira à mão. Em troca, **uma única fonte** sustenta os três modais, e ela exige login e tem licença desconhecida. O roteamento trabalha com tempos médios derivados de frequência, não com horário exato. Falta conferir se as pontas de cada linha no feed correspondem às reais. As tarifas do feed (`fare_attributes`) confirmam os valores da tabela oficial.
- **Plano B:** se os termos de uso proibirem o uso, ou o feed se mostrar incompleto, volta o dataset curado da ADR-005 para metrô e trem, e ônibus viram lacuna declarada.
- **Atualização (30/11/2026):** os termos de uso do feed não foram localizados, nem no portal logado nem na busca pública. O feed segue restrito ao uso local, sem redistribuição, com crédito à SPTrans, e a autorização por escrito será pedida à SPTrans. Ausência de termos publicados não é permissão: o risco continua aberto até haver resposta.
- **Revisitar se:** os termos proibirem o uso, o feed divergir da operação real ou surgir GTFS oficial separado de metrô e trem.

## ADR-012 — Tempo de viagem em metrô e trem estimado pela distância

- **Data:** 02/12/2026
- **Contexto:** no teste do servidor, Mauá → Jundiaí saiu com 214 min e um desvio sem sentido. O motivo é o dado: o GTFS declara o mesmo tempo para qualquer trecho em trilhos (7 ou 8 min por estação na CPTM, 1 min 52 s na Linha 1 do Metrô), sem considerar a distância. A Linha 8 aparecia com 154 min para 42 km. Nos ônibus o problema não se repete (só 4 de 2.236 viagens têm tempos uniformes).
- **Decisão:** em metrô e trem, o tempo de cada trecho é a distância ao longo do traçado (`shapes.txt`) dividida pela velocidade comercial da linha, guardada na camada curada com a fonte de cada valor. Ônibus mantêm o tempo do feed. A distância de um trecho nunca é menor que a linha reta entre as paradas.
- **Consequências:** os tempos passam a respeitar a distância (Linha 1: 41 min; Linha 11 de Barra Funda a Estudantes: 68 min) e o desvio sumiu. Continuam sendo estimativas. Velocidades com fonte: Linhas 1, 2, 3 e 15 do Metrô (relatório de 2025, citado por viatrolebus.com.br) e Linha 11 da CPTM (dado de 2022, citado por diariodotransporte.com.br), todas por imprensa especializada e não lidas no documento original. As demais usam um valor padrão marcado como `estimado` (metrô 32 km/h, trem 40 km/h). Velocidade média única não distingue trechos curtos de longos. A resposta informa a fonte do tempo em cada etapa.
- **Revisitar se:** a SPTrans publicar tempos reais por trecho, houver documento oficial de velocidade por linha, ou a conferência de um trajeto divergir muito da operação.

## ADR-013 — Rota reprovada não volta ao planejador; texto da IA é conferido

- **Data:** 03/12/2026
- **Status:** aceita pelo dono em 04/12/2026 (muda o fluxo desenhado no Dia 1).
- **Contexto:** a arquitetura previa que o validador, ao reprovar uma rota, devolvesse o fluxo ao planejador com limite de tentativas. O planejador é um Dijkstra determinístico sobre dados fixos: repetir daria exatamente a mesma rota e o mesmo erro. Já o texto escrito pela IA pode citar algo que não está nos dados.
- **Decisão:** rota reprovada encerra com "não consigo confirmar", sem nova tentativa; o texto da IA passa por uma conferência em código (cita os desembarques, não cita linha fora do trajeto, não escreve preço) e, se falhar, é trocado por um texto montado pelo código. Preço, tempo, avisos e fontes são sempre escritos por código.
- **Consequências:** sem laço inútil nem chamada extra de LLM. A conferência pega erros grosseiros, não todos: uma orientação inventada sem número de linha pode passar, e isso fica para o dataset de avaliação do Dia 4.
- **Revisitar se:** o planejador passar a oferecer rotas alternativas (aí tentar a próxima faz sentido) ou a avaliação mostrar invenções que a conferência deixa passar.

## ADR-014 — Memória da conversa em processo, por enquanto

- **Data:** 03/12/2026
- **Status:** aceita pelo dono em 04/12/2026. Não substitui a ADR-003.
- **Contexto:** para aceitar perguntas de continuação o grafo precisa guardar estado entre mensagens. O Postgres da ADR-003 pede Docker rodando e senha no `.env`, e não é necessário para o critério do Dia 3.
- **Decisão:** usar o checkpointer em memória do LangGraph agora e trocar pelo de Postgres junto com o Docker (Dia 6).
- **Consequências:** a conversa se perde quando o servidor reinicia e a memória cresce sem limpeza; serve para um processo só, em desenvolvimento. Não pode ir assim para o deploy.
- **Revisitar se:** a interface do Dia 5 precisar de conversas que sobrevivam a reinícios.

## ADR-015 — Amazon Nova 2 Lite como modelo do MVP

- **Data:** 04/12/2026
- **Status:** aceita pelo dono em 04/12/2026.
- **Contexto:** o grafo precisa de um modelo no Amazon Bedrock para interpretar e redigir. Na primeira conta usada, o Claude Haiku 5.5 respondeu 403 (modelo não disponível para a conta) e depois todas as chamadas passaram a responder `Operation not allowed`. Em outra conta, o Nova 2 Lite respondeu. O Claude não foi testado nessa segunda conta.
- **Decisão:** usar `global.amazon.nova-2-lite-v1:0`, definido no `.env`; o código não fixa o modelo.
- **Consequências:** o Dia 3 fecha com IA real. Em uma conversa de 2 mensagens, cada chamada levou de 0,7 a 1,3 s (amostra pequena). O perfil `global.` pode processar o pedido fora da região de origem. Preço e qualidade ainda não foram medidos nem comparados. O acesso local usa `aws login`, com sessão que expira; o deploy vai precisar de outra credencial.
- **Revisitar se:** a avaliação mostrar invenções ou erros de interpretação, o custo medido pesar, ou o Claude ficar disponível e valer a comparação.

## ADR-016 — O texto da IA não é transmitido palavra por palavra

- **Data:** 04/12/2026
- **Status:** proposta.
- **Contexto:** o ADR-009 escolheu SSE. O texto da IA é conferido por código depois de pronto e pode ser trocado pelo texto padrão (ADR-013); transmitir token a token mostraria algo que ainda pode ser rejeitado.
- **Decisão:** `POST /conversa/stream` envia eventos `inicio`, `etapa`, `trajeto` e `fim` (ou `erro`). O trajeto, calculado e validado por código, sai antes; o texto sai inteiro no `fim`, já conferido.
- **Consequências:** a tela mostra o andamento e o cartão do trajeto enquanto o texto é escrito (em uma medição local: trajeto em 1,1 s, resposta em 2,1 s). Não há efeito de digitação vindo do servidor. Se a pessoa fechar a conexão, o turno termina no servidor e fica na memória da conversa.
- **Revisitar se:** as respostas ficarem longas a ponto de a espera pelo texto incomodar.
- **Complemento (05/12/2026):** a pedido do dono, a resposta aparece letra por letra. O efeito é feito no navegador, depois que o texto chega inteiro e conferido.

## ADR-017 — A IA conduz a conversa e chama as ferramentas

- **Data:** 05/12/2026
- **Status:** aceita pelo dono em 05/12/2026 (pediu que a IA converse e use as ferramentas, sem respostas prontas).
- **Contexto:** a IA só preenchia um formulário de intenção; cumprimentos, perguntas de esclarecimento e assuntos fora do escopo recebiam frases fixas. Em teste real, "eae", "osasco", "sé" não chegava a uma rota.
- **Decisão:** um nó `conversar` com chamada de ferramentas (`planejar_trajeto`, `consultar_estacao`, `estacoes_da_linha`, `status_das_linhas`). Rota, tarifa e dados continuam vindo só de código. O texto livre passa por uma conferência (preço, tempo, linha, cor, orientação sem consulta e situação de linha); recusado, a IA tenta mais uma vez e depois entra uma frase reserva.
- **Consequências:** a conversa fica natural e respostas curtas são entendidas. A conferência não verifica cada nome de estação citado em fala livre, e uma estação preenchida pela IA sem a pessoa dizer só é percebida pelo cartão da rota. O custo por mensagem não foi medido. Substitui o Intent Analyzer e o Supervisor.
- **Revisitar se:** a avaliação real mostrar invenções, ferramenta não chamada ou custo alto.

## ADR-018 — Fala livre conferida por regras e, quando afirma algo, por um juiz antes do envio

- **Data:** 05/12/2026
- **Status:** aceita pelo dono em 05/12/2026.
- **Contexto:** a conversa livre (ADR-017) podia citar estações ou afirmar fatos sem fonte. Em teste real, a IA inventou horários para levar bicicleta e o juiz aprovou, alegando "fontes oficiais" que não existiam.
- **Decisão:** primeiro regras em código (inclui estação não dita pela pessoa nem vinda das ferramentas, horários e regras da rede sem fonte); depois, só se a fala afirma algo sobre transporte, o juiz `judge-conversa`. Reprovada, a IA tenta mais uma vez; persistindo, ou sem veredito, sai um texto escrito por código. As notas do juiz de trajeto continuam só na avaliação.
- **Consequências:** mensagens afirmativas ganham uma chamada a mais, com mais espera e gasto. O juiz não é confiável sozinho: errou a troca entre origem e destino nos casos guardados. As regras são por padrões e não pegam toda invenção. A cota da conta para o modelo é de 20 pedidos por minuto, e testes seguidos já receberam `ThrottlingException`.
- **Mudança (05/12/2026):** a pedido do dono, o juiz passou a conferir toda fala livre e também se ela faz sentido para o que a pessoa disse (`judge-conversa-v4`). O código reconhece as estações da mensagem, obriga a ferramenta quando a IA só fala e barra dúvida sobre estação que existe. O juiz ainda aprovou, na calibração, negar uma estação, trocar origem por destino e perguntar de novo o que foi dito.
- **Revisitar se:** a cota limitar o uso publicado, aparecer invenção que as regras deixem passar, ou a espera incomodar.

## ADR-019 — Lugares são achados no OpenStreetMap e levados à estação mais próxima

- **Data:** 05/12/2026
- **Status:** aceita pelo dono em 05/12/2026.
- **Contexto:** a pessoa quer ir a lugares (loja, museu, endereço), não só a estações. A IA não pode dizer de memória onde um lugar fica.
- **Decisão:** quando origem ou destino não é estação nem nome parecido, consultar o Nominatim público, limitado à Grande São Paulo, e escolher a estação mais próxima em linha reta (até 3 km). A resposta mostra o nome e o endereço achados.
- **Consequências:** o texto do lugar digitado é enviado a um serviço externo. O serviço pede no máximo uma busca por segundo, identificação e crédito; não serve para muito tráfego. Linha reta não é o caminho a pé, e o resultado pode ser o lugar errado: por isso o endereço fica à vista.
- **Revisitar se:** o uso passar do limite do serviço, os resultados errarem com frequência ou for preciso rota a pé.

## ADR-020 — Vercel para o MVP, com a memória da conversa no navegador

- **Data:** 05/12/2026
- **Status:** aceita pelo dono em 05/12/2026 (Vercel em vez de EC2).
- **Contexto:** a hospedagem sem estado pode atender cada mensagem em uma cópia diferente do backend; a memória em processo (ADR-014) se perderia.
- **Decisão:** a resposta devolve a memória assinada (HMAC, `SEGREDO_MEMORIA`) e o navegador a envia de volta. A rede montada pode ser guardada em `datasets/processed/vercel-api/dados/rede.pkl` (`montar_publicacao.py`) para o servidor subir rápido.
- **Consequências:** a conversa continua em qualquer cópia e depois de reinício; o pacote cresce com o histórico e não é cifrado. Carga medida: cerca de 3 s a partir do GTFS e 0,5 s do arquivo pronto. O arquivo pronto deriva do GTFS e segue fora do Git.
- **Revisitar se:** entrar banco de dados ou o projeto sair da Vercel.

**Complemento (05/12/2026):** na Vercel, a API usa a identidade OIDC do projeto para assumir um papel da AWS (`AWS_ROLE_ARN`), sem chave guardada. O pacote publicado é montado por `montar_publicacao.py`. O envio da rede derivada do GTFS para a Vercel depende do ok do dono.

**Publicação (05/12/2026):** site em https://como-usar-sp.vercel.app e API em https://como-usar-sp-api.vercel.app, publicados por linha de comando, sem publicação automática pelo GitHub (o pacote da API precisa dos dados, que não estão no repositório). A API só atende quem traz `CHAVE_DA_API`. Para republicar a API: `uv run python montar_publicacao.py` e, em `datasets/processed/vercel-api`, `npx vercel deploy --prod`. O site: `npx vercel deploy --prod` em `frontend/`.
