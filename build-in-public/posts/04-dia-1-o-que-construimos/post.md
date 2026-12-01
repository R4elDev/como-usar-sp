Dia 1 de 7 — [A fundação que construímos antes do app]

GANCHO

- Comecei um MVP de 7 dias para explicar trajetos de transporte público de São Paulo. [DESENVOLVER: por que escolhi esse problema?]
- Fecho o Dia 1 com uma premissa corrigida e 11 decisões registradas. [DESENVOLVER: o que mudou quando validei os dados?]
- Montei a fundação do projeto e coloquei o blog no ar. [DESENVOLVER: o que considero construção antes do app funcionar?]

O QUE FIZEMOS

- Dados: validei o GTFS em 30/11/2026; 1.351 rotas de ônibus, 7 de trem CPTM, 9 de metrô, 22.277 paradas e 0 erros de integridade. [DESENVOLVER: o que essa checagem permite afirmar?]
- Decisões: registrei 11 ADRs; monorepo, monólito modular, Postgres em Docker, Langfuse Cloud e tarifas em código. [DESENVOLVER: por que essas escolhas cabem no prazo?]
- Harness: organizei CLAUDE.md, AGENTS.md e 12 skills como procedimentos. [DESENVOLVER: como separei contexto, passos e verificação?]
- Time: organizei 8 agentes; Maestro Claude, 3 pesquisadores Haiku e 4 Codex para relatos, design, blog e mobile. [DESENVOLVER: como distribuo o trabalho e mantenho a revisão?]
- Design: adotei lettering a lápis com dados Hershey, aviso de licença e imagem-herói por post; design fica com Codex. [DESENVOLVER: por que essa identidade combina com o projeto?]
- Blog: coloquei https://como-usar-sp-blog.netlify.app no ar; estático, com títulos que se escrevem a lápis em CSS próprio, sem JavaScript. [DESENVOLVER: como quero contar o processo?]

POR QUE ESSA FASE IMPORTA

- Registrei as decisões com os motivos antes de avançar no código do app. [DESENVOLVER: o que quero conseguir revisitar depois?]
- Conferi as tarifas em fontes independentes: ônibus R$ 5,30, metrô/trem R$ 5,40 e integração R$ 9,38; os valores do feed bateram. [DESENVOLVER: por que validar antes de confiar?]
- Estruturei procedimentos e verificações repetíveis, incluindo o sensor que barra rascunhos na publicação de produção. [DESENVOLVER: o que preciso conferir a cada entrega?]
- Mantive agentes especializados com revisão: pesquisadores marcam NÃO CONFIRMADO e o Maestro confere. [DESENVOLVER: qual responsabilidade continuo assumindo ao delegar?]
- Reduzi as páginas de artigo de cerca de 4,6 MB para cerca de 70 KB no celular. [DESENVOLVER: por que o peso da página importa para quem acompanha?]

ERROS E APRENDIZADOS

- Errei a premissa sobre dados oficiais de metrô e trem; a validação levou à ADR-011, que substituiu parcialmente a ADR-005. [DESENVOLVER: como reagi à evidência contrária?]
- Quase publiquei um logo de 2,87 MB em todas as páginas; a sincronização sobrescreveu a versão otimizada e agora há teste. [DESENVOLVER: o que passei a verificar depois da sincronização?]
- Encontrei login obrigatório no site novo do Netlify e corrigi o acesso. [DESENVOLVER: como conferir a experiência de quem chega ao blog?]

RISCO ABERTO

- Procurei os termos de uso do GTFS e não os localizei. [DESENVOLVER: por que não encontrar não significa ter permissão?]
- Mantenho o feed apenas para uso local, sem redistribuição. [DESENVOLVER: qual limite estou respeitando enquanto aguardo autorização?]
- Vou pedir autorização por escrito à SPTrans. [DESENVOLVER: o que ainda preciso esclarecer antes de ampliar o uso?]

PROXIMO PASSO

- Vou começar o Dia 2 pelo backend em FastAPI. [DESENVOLVER: qual parte da fundação vira implementação primeiro?]
- Vou trabalhar na ingestão do GTFS, respeitando a restrição de uso local. [DESENVOLVER: como levo os dados validados ao backend?]
- Quero chegar ao primeiro trajeto validado. [DESENVOLVER: que evidência vou mostrar para considerar essa entrega pronta?]

FECHAMENTO

- Vou compartilhar os próximos passos deste MVP de 7 dias em Build in Public. [DESENVOLVER: como convido quem quer acompanhar o Dia 2?]
- Vou registrar entregas, erros e mudanças de decisão ao longo do caminho. [DESENVOLVER: que conversa quero abrir com quem está acompanhando?]
