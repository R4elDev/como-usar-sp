# Pedido: imagem de estudo "Como o GTFS se liga e como tratamos"

Objetivo: o dono do projeto está aprendendo. A imagem é material de estudo, não post.
Use só os fatos abaixo, tirados do feed local e do código. Não acrescente números.

## Saída

- `estudo/gtfs-relacoes.svg` (dentro de build-in-public) e uma versão PNG ao lado.
- Formato horizontal, legível numa tela de notebook. Identidade visual do projeto.
- Português com acentos corretos.

## Parte 1: as tabelas e as chaves

routes.txt --route_id--> trips.txt --trip_id--> stop_times.txt --stop_id--> stops.txt
trips.txt --trip_id--> frequencies.txt
trips.txt --shape_id--> shapes.txt

| Tabela | Pergunta que responde | Quantidade | Exemplo real (Linha 1-Azul) |
|---|---|---|---|
| routes | Quais linhas existem? | 1.367 | METRÔ L1, TUCURUVI - JABAQUARA, route_type 1 (metrô) |
| trips | Quais viagens e sentidos? | 2.268 | METRÔ L1-0, sentido Tucuruvi, shape_id 17838 |
| stop_times | Por onde passa, em que ordem? | 99.217 linhas | 04:00:00 → 18852; 04:01:52 → 18851; 04:03:44 → 18853 |
| stops | O que é cada código? | 22.277 | 18852 Jabaquara; 18851 Conceição; 18853 São Judas |
| frequencies | De quanto em quanto tempo? | 40.316 linhas | 04h: 900 s (15 min); 07h: 60 s (1 min) |
| shapes | Qual o desenho do caminho? | cerca de 60 MB | coordenadas com distância acumulada |

route_type: 1 metrô, 2 trem, 3 ônibus.

## Parte 2: como tratamos

1. Ler e guardar (`carregar`, em backend/app/services/gtfs.py): horários viram segundos desde o início da viagem.
2. Conferir (`validar`): rotas, viagens e paradas referenciadas existem. Resultado: 0 erros de integridade.
3. Corrigir o que não serve: em metrô e trem o feed repete o mesmo tempo (112 s em cada um dos 22 trechos da Linha 1). Usamos distância do traçado ÷ velocidade comercial (ADR-012). Velocidades vêm de imprensa ou são estimadas. Ônibus mantêm o tempo do feed.
4. Completar o que falta (datasets/curado/transporte.json): baldeações a pé (tempos estimados) e apelidos de estações.
5. Montar o grafo (NetworkX) e achar o menor tempo (Dijkstra).
6. Responder: caminho, tempo estimado e tarifa. A tarifa vem de datasets/tarifas.json, não do feed.

## O que não usamos ou não sabemos (mostrar na imagem)

- calendar.txt: só conferimos se existe; ainda não separamos dia útil de fim de semana.
- fare_attributes e fare_rules: não usados.
- O feed não diz se uma linha está parada.
