# Validação de trajetos

Conferência das respostas do planejador contra fonte externa ao código e ao GTFS.

## Vila Madalena → Sé (02/12/2026)

| Item | Resposta do sistema | Conferência |
|---|---|---|
| 1ª etapa | Linha 2-Verde, sentido Vila Prudente, até Paraíso (6 paradas) | Ordem das estações igual à do diagrama da Linha 2 na Wikipédia |
| Baldeação | Paraíso, 4 min | Paraíso aparece como ligação com a Linha 1. O tempo de 4 min é **estimativa nossa** |
| 2ª etapa | Linha 1-Azul, sentido Tucuruvi, até Sé (4 paradas) | Ordem igual à do diagrama da Linha 1 na Wikipédia |
| Tarifa | R$ 5,40 (comum); R$ 5,92 (vale-transporte) | Página oficial da SPTrans, atualizada em 06/01/2026 |
| Tempo | 23,4 min | **Estimativa**, sem conferência independente |

Fontes:

- <https://pt.wikipedia.org/wiki/Predefini%C3%A7%C3%A3o:Metr%C3%B4_de_S%C3%A3o_Paulo/Linha_1>
- <https://pt.wikipedia.org/wiki/Predefini%C3%A7%C3%A3o:Metr%C3%B4_de_S%C3%A3o_Paulo/Linha_2>
- <https://www.sptrans.com.br/historico-de-tarifas/>

**Alcance:** a Wikipédia é fonte secundária. O site de transparência do Metrô respondeu com erro 503 em 02/12/2026. Falta conferir o trajeto e o tempo no aplicativo ou site oficial.

## Lacunas achadas na rede (02/12/2026)

Uma varredura por estações de trilho a menos de 400 m uma da outra e sem ligação achou três: Consolação ↔ Paulista, Pinheiros ↔ Pinheiros Metrô e Vila Prudente ↔ Vila Prudente (monotrilho). As três entraram na camada curada com tempo **estimado**.

## Medições de 02/12/2026

| Medida | Antes | Depois |
|---|---|---|
| Mauá → Jundiaí (estimativa do planejador) | 214 min, com desvio pela Linha 8 | 139 min, 1 baldeação |
| Distância do traçado entre Brás e Tatuapé (Linhas 11 e 12) | 30 m e 26 m no feed | linha reta, cerca de 4,1 km |
| Testes automatizados | | 36 passando |

Os tempos são saídas do planejador e não foram conferidos em fonte independente.
