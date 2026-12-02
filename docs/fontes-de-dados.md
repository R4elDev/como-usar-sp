# Fontes de dados — discovery (Dia 1, 30/11/2026)

Resultado da pesquisa do Dia 1. Cada afirmação cita a fonte. O que não foi confirmado está marcado como **NÃO CONFIRMADO** e não deve ser tratado como fato.

## Resumo

| Fonte | Situação | Uso no MVP |
|---|---|---|
| GTFS da SPTrans (ônibus, metrô e trem) | Baixado e validado em 30/11/2026: 1.351 rotas de ônibus, 7 de trem e 9 de metrô; licença e termos não confirmados | **Base única do MVP** (ADR-011), sujeita a confirmar os termos |
| API Olho Vivo (SPTrans) | Exige cadastro e token; limites e termos de uso não localizados | Fora do núcleo do MVP |
| Metrô de SP | Sem GTFS próprio e sem feed de status oficial; as linhas aparecem no GTFS da SPTrans | Via GTFS da SPTrans |
| CPTM / ViaMobilidade / ViaQuatro | Sem GTFS próprio; as linhas aparecem no GTFS da SPTrans | Via GTFS da SPTrans |
| EMTU | GTFS de 2017, atualizado pela última vez em 2020 | Descartado (desatualizado) |
| Tarifas | Tabela oficial da SPTrans, atualizada em 06/01/2026 | **Motor determinístico com tabela datada** |
| Geocodificação | Nominatim público é restrito; alternativas com plano gratuito | LocationIQ + índice próprio de estações |

## Ônibus — SPTrans

- **GTFS estático:** disponível pelo portal de desenvolvedores, que exige cadastro e login: <https://www.sptrans.com.br/desenvolvedores/>. Não há URL de download direto. Há espelho de terceiros no Transitland: <https://www.transit.land/feeds/f-6gy-sptrans>. Licença e conteúdo de `stop_times`/`frequencies`: NÃO CONFIRMADO.
- **API Olho Vivo** (posição, previsão, linhas e paradas): <https://www.sptrans.com.br/desenvolvedores/api-do-olho-vivo-guia-de-referencia/documentacao-api/>. Acesso por HTTPS, com token obtido no DevPlace, seguido de `POST /Login/Autenticar?token=...`. Limites de requisição e termos de uso: NÃO CONFIRMADO.
- **Bilhetagem:** não é aberta.

## Metrô e trens

- **Metrô de SP:** sem GTFS oficial e sem feed de status operacional. O portal de transparência traz só relatórios em PDF: <https://transparencia.metrosp.com.br>.
- **CPTM / ViaMobilidade (linhas 5, 8 e 9) / ViaQuatro (linha 4):** sem GTFS ou dados abertos oficiais encontrados.
- **EMTU:** GTFS no catálogo do Banco Mundial, dados de 2017 e última atualização em 2020: <https://datacatalog.worldbank.org/search/dataset/0043633/sao-paulo-brazil-general-transit-feed-specification-gtfs>. Descartado.
- **Atualização de 30/11/2026:** a busca inicial não achou GTFS próprio dessas operadoras, mas o **GTFS da SPTrans traz as linhas de metrô e trem** (veja "Validação do GTFS" abaixo). A decisão passou a ser usá-lo como base única, com uma camada curada por nós por cima (ADR-011).
- **Atenção a nomes:** estações mudam de nome por naming rights. Exemplo: "Jardim Silveira" é "Jardim Silveira - Leo Madeiras" desde 01/10/2025 (<https://propmark.com.br/?p=121932>). O dataset precisa guardar aliases.

## Validação do GTFS (30/11/2026)

Feed baixado do portal de desenvolvedores da SPTrans (com login) e validado localmente.

| Item | Resultado |
|---|---|
| Arquivos obrigatórios | `agency`, `stops`, `routes`, `trips`, `stop_times` e `calendar` presentes |
| Arquivos opcionais | `frequencies`, `shapes`, `fare_attributes`, `fare_rules`. **Sem** `transfers`, `calendar_dates` e `feed_info` |
| Atualidade | Feed identificado como de 30/11/2026; calendário de 01/10/2023 a 01/06/2027 |
| Volume | 22.277 paradas, 1.367 rotas, 2.268 viagens, 99.217 linhas em `stop_times`, 40.316 em `frequencies` |
| Rotas por tipo | 1.351 ônibus, 7 trem (CPTM L07 a L13), 9 metrô (L1 a L6, 15, 17A, 17W) |
| Integridade | 0 paradas inexistentes em `stop_times`; 0 viagens com rota inexistente; todas as viagens têm `stop_times` e `frequencies` |
| Modelo de horário | Por frequência: uma viagem-modelo por rota e sentido, mais intervalos (`headway_secs`) por faixa horária |

**Tarifas do próprio feed (`fare_attributes`, janela de 10800 s):** CPTM 5,40; Metrô 5,40; ônibus 5,30; ônibus + CPTM 9,38; ônibus + Metrô 9,38; ônibus + Metrô + CPTM 14,68. Isso confirma a tarifa unitária do Metrô e traz a integração tripla.

**O que o feed não traz:** baldeações a pé (`transfers`), nomes alternativos de estações e feed de status operacional. Esses pontos ficam na camada curada ou como lacuna declarada.

**Ainda não confirmado:** termos de uso e licença do feed; se as pontas de cada linha no feed correspondem às reais.

**Limitações achadas em 02/12/2026:** em metrô e trem os tempos entre estações são uniformes e não servem para estimar viagem (ADR-012). Em `shapes.txt`, a distância acumulada das Linhas 11 e 12 da CPTM salta cerca de 4 km entre Brás e Tatuapé; o código usa a linha reta nesse trecho. Velocidades comerciais usadas, com fonte: <https://viatrolebus.com.br/2026/01/monotrilho-lidera-velocidade-media-entre-as-linhas-do-metro/> e <https://diariodotransporte.com.br/2022/04/26/cptm-diminui-em-sete-minutos-o-tempo-total-de-viagem-na-linha-11-coral/>.

## Tarifas

Fonte oficial: <https://www.sptrans.com.br/historico-de-tarifas/> (atualizada em 06/01/2026). Valores conferidos também em reportagens independentes (<https://diariodotransporte.com.br/2026/01/05/tarifas-de-transportes-coletivos-estao-mais-altas-em-mais-duas-capitais-rio-de-janeiro-e-salvador/>, <https://www.correiodamanha.com.br/nacional/sao-paulo/2026/01/245984-integracao-onibus-metro-sobe-para-rs-938.html>).

| Item | Valor (R$) |
|---|---|
| Ônibus comum | 5,30 |
| Ônibus estudante | 2,65 |
| Ônibus vale-transporte | 5,82 |
| Metrô/trem (unitário, comum) | 5,40 |
| Metrô/trem (vale-transporte) | 5,92 |
| Metrô/trem (estudante) | 2,70 |
| Integração ônibus + metrô/trem (comum) | 9,38 |
| Integração ônibus + metrô/trem (vale-transporte) | 11,32 |
| Integração ônibus + metrô/trem (estudante) | 5,35 |

Reconferido na página oficial em 02/12/2026. Regras: ônibus comum permite 4 embarques em 3 h; vale-transporte, 2 em 3 h; estudante, 4 em 2 h. Integração comum: até 3 ônibus em 3 h mais 1 entrada no metrô/trem nas 2 primeiras horas; com vale-transporte, 1 ônibus.

A tabela usada pelo código está em `datasets/tarifas.json`, com fonte e data. Bilhetes 24h, mensal, semanal e madrugador ficaram de fora.

**Troca de linha sem nova cobrança:** a lista vem de fonte secundária (<https://diariodacptm.blogspot.com/p/transferencias-cptm-metro.html>; Consolação ↔ Paulista pela Wikipédia). Em Tatuapé e Corinthians-Itaquera a troca gratuita entre Metrô e CPTM tem horário. Estações fora da lista geram total "não confirmado".

## Geocodificação

- **Nominatim público:** limite de 1 requisição por segundo, User-Agent obrigatório, sem autocomplete, atribuição obrigatória e política que pode mudar sem aviso: <https://operations.osmfoundation.org/policies/nominatim/>. Não será usado em produção sem cache.
- **LocationIQ (escolhido):** plano gratuito com 5.000 requisições/dia e 2/s; contas gratuitas podem guardar respostas por até 48 h; exige atribuição: <https://locationiq.com/pricing>.
- **Geoapify (reserva):** 3.000 créditos/dia, atribuição obrigatória, regras de cache NÃO CONFIRMADAS: <https://www.geoapify.com/pricing>.

## Roteamento

| Opção | Avaliação |
|---|---|
| **Grafo próprio (NetworkX)** | Viável e suficiente para o MVP. Dijkstra com peso fixo não captura espera por horário; o MVP usa tempos médios e frequências aproximadas, declarando essa limitação. |
| OpenTripPlanner | Exigiria servidor Java, GTFS completo e extrato OSM. Pesado demais para 7 dias. Candidato à v2. |
| Valhalla | Suporte a transporte público NÃO CONFIRMADO. Descartado. |
| Google Routes | Suporte e cobrança do modo TRANSIT NÃO CONFIRMADOS. Descartado por ora. |

## Riscos para o prazo

1. Uma única fonte (GTFS da SPTrans) sustenta os três modais. Se os termos de uso a proibirem, o plano B é o dataset curado para metrô e trem, com escopo pequeno.
2. O GTFS exige login e tem termos de uso e licença não confirmados.
3. Sem feed de status operacional, o assistente **não sabe** se uma linha está parada e deve dizer isso.
4. Tarifas mudam todo janeiro; a tabela precisa ser datada.
5. A licença de redistribuição das fontes é desconhecida; o repositório público não deve incluir dados brutos de terceiros (`datasets/raw/` fica no `.gitignore`).

## Pendências abertas

- Escolher o trajeto de teste (trajeto-âncora) para validar o primeiro caminho de ponta a ponta. Ficou para depois.
- **Termos de uso do GTFS: não localizados.** O dono procurou no portal logado da SPTrans em 30/11/2026 e não os encontrou, e a busca pública também não achou. Próximo passo: pedir autorização por escrito à SPTrans. Enquanto isso, o feed fica só para uso local (`datasets/raw/`, fora do Git), sem redistribuição, com crédito à SPTrans.
- Conferir se as pontas de cada linha de metrô e trem no GTFS correspondem às reais.
- Token da API Olho Vivo: a autenticação respondeu `false` com o token do portal (testado em 30/11/2026). Não bloqueia o MVP, que não depende de tempo real.
