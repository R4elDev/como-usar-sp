Dia 1 — Antes de codar, organizei as instruções.

No Como Usar SP, quero construir um assistente que explique trajetos de transporte público. Antes de escrever código, defini o escopo e as regras para os agentes.

Errei logo na primeira: a skill que escrevi com o Claude era um documento informativo sobre o produto. Percebi que skill não é lugar de informação, é procedimento. O briefing virou o CLAUDE.md; as skills passaram a descrever passos e verificações.

Hoje, o CLAUDE.md é a leitura padrão de qualquer agente. Ele reúne o que o MVP faz, o que fica de fora e regras como nunca inventar dados de transporte e nunca deixar a IA calcular tarifas. O AGENTS.md aponta para essa leitura e para os procedimentos.

São 10 skills: delegar, registrar decisões, curar dados, atualizar tarifas, ingerir GTFS, criar nós do grafo, avaliar qualidade, relatar mudanças, validar antes de publicar e fechar o dia.

É o que estou tratando como engenharia de harness: preparar as instruções e as verificações que orientam o trabalho dos agentes. A descrição do produto dá contexto; o procedimento diz como agir e como conferir o resultado.

Isso ainda não é o app entregue. É a base para trabalhar nele com escopo e critérios claros.

Vou acompanhar essa preparação junto com as entregas dos 7 dias. O próximo passo do cronograma é backend e dados.
