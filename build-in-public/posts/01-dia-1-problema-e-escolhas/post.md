Dia 1 de 7 — Como Usar SP 🚇

Já tive dificuldade para me locomover por São Paulo. Daí nasceu o Como Usar SP: um assistente de IA para explicar onde embarcar, qual sentido pegar e onde fazer baldeação.

No primeiro dia, precisei corrigir uma premissa.

A busca inicial não encontrou dados oficiais de metrô e trem em GTFS, formato de dados de transporte. Achei que não havia e decidi montar nossa própria base.

No mesmo dia, o GTFS da SPTrans foi baixado e validado. Ele traz 1.351 rotas de ônibus, 7 de trem da CPTM e 9 de metrô. A conclusão inicial estava errada: não encontrar na busca não significa que o dado não existe.

Revisei a decisão na ADR-011: o GTFS passa a ser a base dos três modais. A curadoria própria vira uma camada de correção para nomes alternativos, baldeações a pé e lacunas verificadas.

Procurei os termos de uso do GTFS e não os encontrei. Ausência de termos publicados não é permissão. Vou pedir autorização por escrito à SPTrans. Até lá, uso o feed só localmente, sem redistribuir. Se proibirem, o plano B é curar metrô e trem e declarar a lacuna dos ônibus.

Mantive o monorepo: frontend e backend juntos para acompanhar as mudanças no contrato da API. E o monólito modular: um serviço com responsabilidades separadas. Com um desenvolvedor e 7 dias, microsserviços acrescentariam complexidade de rede, autenticação e rastreamento.

Acompanhe o cronograma: backend e dados, IA, avaliação, interface, testes e lançamento. Vou registrar também os erros e as mudanças de decisão.
