---
name: curar-dataset-transporte
description: Procedimento para manter a camada curada que corrige o GTFS da SPTrans (nomes alternativos de estações, baldeações a pé e lacunas) em datasets/curado/. Use ao adicionar ou corrigir qualquer informação de rede que o feed não traz ou traz errada.
---

# Curar a camada de correção do GTFS

Desde a ADR-011, a **base é o GTFS da SPTrans**. A camada curada **não duplica a rede**: ela só corrige o que o feed não tem. **Nunca preencha de memória da LLM.** Cada registro cita uma fonte verificável.

## O que entra na camada

| Arquivo | Conteúdo |
|---|---|
| `datasets/curado/aliases.json` | Nomes alternativos de estações e paradas: naming rights, grafias comuns, nomes antigos |
| `datasets/curado/baldeacoes.json` | Baldeações a pé entre estações ou paradas próximas, com tempo (o feed não tem `transfers`) |
| `datasets/curado/lacunas.json` | Linhas, trechos ou informações ausentes ou duvidosas no feed, com a evidência |

Proposta v0 de campos (ajuste via `registrar-decisao`):

- `aliases`: `stop_id` (do GTFS), `nome_oficial`, `aliases[]`, `fonte_url`, `verificado_em`.
- `baldeacoes`: `de_stop_id`, `para_stop_id`, `tempo_min`, `tempo_estimado` (bool), `observacao`, `fonte_url`, `verificado_em`.
- `lacunas`: `tipo` (linha|trecho|informacao), `descricao`, `evidencia_url`, `verificado_em`.

Referencie sempre `stop_id` e `route_id` **do GTFS**. Não crie ids próprios para o que já existe no feed.

## Passos

1. Identifique a divergência: uma estação que o usuário chama por outro nome, uma baldeação que o feed não conhece, uma linha ou ponta que não bate com a realidade.
2. Busque a **fonte oficial** (página da operadora, comunicado). Anote a URL e a data.
3. Localize o `stop_id` ou `route_id` no GTFS (`datasets/raw/_sptrans_gtfs/`). Estações têm **vários** `stop_id` (por exemplo, Palmeiras-Barra Funda aparece em 4). Registre todos os relevantes.
4. Escreva o registro no arquivo certo, com `fonte_url` e `verificado_em`.
5. Rode a validação (abaixo) e corrija até passar.
6. Commit por assunto: `data: alias Jardim Silveira - Leo Madeiras`.

## Exemplo conhecido

"Jardim Silveira - Leo Madeiras" é o nome oficial desde 01/10/2025 (`https://propmark.com.br/?p=121932`). O feed usa "Jardim Silveira" (stop_id 18951). O alias liga os dois.

## Validação (viram testes Pytest)

- Todo `stop_id` e `route_id` citado existe no GTFS (ou no **fixture sintético** de teste).
- Aliases não colidem entre estações diferentes.
- Toda baldeação tem tempo e, se não for medido, `tempo_estimado: true`.
- Toda entrada tem `fonte_url` e `verificado_em`.
- Nenhuma baldeação referencia a mesma parada nos dois lados.

Os testes **não dependem do GTFS real**: usam um fixture pequeno e sintético versionado. O GTFS bruto não vai para o Git.

## Não fazer

- Não copie a rede do feed para dentro da camada curada.
- Não invente tempo de baldeação. Sem medição, estime e marque.
- Não cite fonte sem URL.
- Não commite `datasets/raw/`.

## Plano B (ADR-011)

Se os termos de uso do GTFS proibirem o uso, esta skill volta a ser a de ADR-005: curar estações, linhas, sentidos, conexões e tempos de metrô e trem, linha a linha, a partir de fontes oficiais. Isso só acontece com decisão do usuário e nova ADR.
