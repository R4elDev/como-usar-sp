# Fontes de dados — discovery (Dia 1, 30/11/2026)

Resultado da pesquisa do Dia 1. Cada afirmação cita a fonte. O que não foi confirmado está marcado como **NÃO CONFIRMADO** e não deve ser tratado como fato.

## Resumo

| Fonte | Situação | Uso no MVP |
|---|---|---|
| GTFS da SPTrans (ônibus) | Atrás de login no portal de desenvolvedores; data de atualização e licença não confirmadas | Candidato para a fase de ônibus |
| API Olho Vivo (SPTrans) | Exige cadastro e token; limites e termos de uso não localizados | Fora do núcleo do MVP |
| Metrô de SP | Nenhum GTFS ou feed de status oficial encontrado | **Grafo curado manualmente** |
| CPTM / ViaMobilidade / ViaQuatro | Nenhum GTFS ou dado aberto oficial encontrado | **Grafo curado manualmente** |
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
- **Consequência:** a rede metroferroviária será modelada como um **dataset curado por nós** (estações, linhas, sentidos, conexões e tempos médios), versionado em `datasets/`.
- **Atenção a nomes:** estações mudam de nome por naming rights. Exemplo: "Jardim Silveira" é "Jardim Silveira - Leo Madeiras" desde 01/10/2025 (<https://propmark.com.br/?p=121932>). O dataset precisa guardar aliases.

## Tarifas

Fonte oficial: <https://www.sptrans.com.br/historico-de-tarifas/> (atualizada em 06/01/2026). Valores conferidos também em reportagens independentes (<https://diariodotransporte.com.br/2026/01/05/tarifas-de-transportes-coletivos-estao-mais-altas-em-mais-duas-capitais-rio-de-janeiro-e-salvador/>, <https://www.correiodamanha.com.br/nacional/sao-paulo/2026/01/245984-integracao-onibus-metro-sobe-para-rs-938.html>).

| Item | Valor (R$) |
|---|---|
| Ônibus comum | 5,30 |
| Ônibus estudante | 2,65 |
| Ônibus vale-transporte | 5,82 |
| Metrô/trem (unitário) | 5,40 |
| Integração ônibus + metrô/trem (comum) | 9,38 |
| Integração ônibus + metrô/trem (vale-transporte) | 11,32 |

Regra de integração (SPTrans): até 3 embarques de ônibus em 3 horas, mais 1 de metrô/trem nas primeiras 2 horas. Os produtos da CPTM têm valores próprios e não podem ser misturados com os da SPTrans.

A tabela completa (bilhetes 24h, mensal, semanal, madrugador) está no relatório de pesquisa e será versionada em `datasets/tarifas.json` com **data e fonte em cada valor**.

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

1. Sem GTFS oficial de metrô e trem, a curadoria manual é trabalho do Dia 2 e precisa de escopo pequeno.
2. Dados de ônibus dependem de login e de termos de uso não confirmados.
3. Sem feed de status operacional, o assistente **não sabe** se uma linha está parada e deve dizer isso.
4. Tarifas mudam todo janeiro; a tabela precisa ser datada.
5. A licença de redistribuição das fontes é desconhecida; o repositório público não deve incluir dados brutos de terceiros (`datasets/raw/` fica no `.gitignore`).

## Pendências abertas

- Confirmar o endereço da **FIAP Paulista**. O PDI oficial lista a sede em Av. Lins de Vasconcelos, 1264 (Cambuci); um cadastro do PMI cita Av. Paulista, 1006, 7º andar.
- Confirmar a tarifa unitária do Metrô no painel oficial de 2026.
- Testar o cadastro, o login e o download do GTFS da SPTrans.
