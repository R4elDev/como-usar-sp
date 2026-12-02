Dia 2 — Dado oficial também erra.

Pedi um trajeto de Mauá a Jundiaí. A resposta veio com 214 minutos e um desvio sem sentido.

O problema estava nos dados: o GTFS da SPTrans repetia tempos entre estações de metrô e trem, sem considerar a distância de cada trecho.

Passei a estimar esses tempos pela distância e pela velocidade comercial da linha. O desvio sumiu e o resultado caiu para 139 minutos. Continua sendo uma estimativa, sem conferência independente do tempo.

Só que a distância também enganava: entre Brás e Tatuapé, o traçado indicava 30 metros para cerca de 4 km. Agora o cálculo não aceita uma distância menor que a linha reta entre as estações. Registrei a decisão na ADR-012.

Uma varredura encontrou ainda três ligações que faltavam: Consolação–Paulista, Pinheiros–Pinheiros Metrô e Vila Prudente–monotrilho. Incluí as conexões com tempos estimados.

Fechei esta etapa em 02/12 com a API planejando trajetos entre estações de metrô e trem, com baldeações, tempo estimado e tarifa. São 36 testes passando. Quando não consigo confirmar a tarifa, o sistema diz que não sabe.

Ainda não há IA, conversa nem tela. Estou um dia atrás do cronograma; o próximo passo é a camada de IA.

O aprendizado que levo: vou precisar questionar os dados mesmo quando a fonte é oficial. E deixar claro onde termina a conferência e começa a estimativa.
