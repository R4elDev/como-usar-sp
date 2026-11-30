---
name: curar-dataset-transporte
description: Procedimento para adicionar, corrigir ou validar linhas, estações, conexões e aliases de nomes do dataset curado de metrô e trem em datasets/rede/. Use sempre que mexer nos dados da rede metroferroviária.
---

# Curar o dataset de metrô e trem

Não existe GTFS oficial de metrô e trem. Este dataset é **nossa fonte de verdade** e precisa ser verificável. **Nunca preencha de memória da LLM.**

## Estrutura (proposta v0, ajuste via `registrar-decisao`)

```
datasets/rede/
  linhas.json      id, nome, operadora, cor, estacoes_em_ordem[], fonte_url, verificado_em
  estacoes.json    id, nome_oficial, aliases[], linhas[], municipio, lat, lon, fonte_url, verificado_em
  conexoes.json    de, para, tipo (trem|baldeacao_a_pe|integracao), tempo_min, tempo_estimado (bool), fonte_url
```

Todo registro tem `fonte_url` e `verificado_em` (data). Tempo sem medição oficial tem `tempo_estimado: true`.

## Passos

1. Escolha **uma linha por vez**. Ordem sugerida: linhas 1, 2, 3 e 8 primeiro.
2. Busque a **lista oficial de estações em ordem** e o sentido (estação-terminal) em página oficial da operadora. Anote a URL.
3. Registre cada estação com `nome_oficial` e **aliases** (nomes antigos, naming rights, grafias comuns). Exemplo: "Jardim Silveira - Leo Madeiras" (oficial desde 01/10/2025) e "Jardim Silveira".
4. Registre as conexões de trem entre estações adjacentes, nos dois sentidos.
5. Registre as **baldeações** entre linhas (mesma estação ou a pé), com tempo e se é estimado.
6. Rode a validação (abaixo). Corrija até passar.
7. Commit por linha: `data: linha 8-Diamante (N estações)`.

## Validação (viram testes Pytest)

- Ids únicos e estáveis (slug sem acento).
- Toda referência de linha e estação existe.
- Toda conexão de trem tem a volta.
- Nenhuma estação órfã.
- Aliases não colidem entre estações diferentes.
- Todo registro tem `fonte_url` e `verificado_em`.
- Cada linha tem estações em ordem sem repetição.

## Não fazer

- Não copie de agregador sem licença confirmada. Preferir fonte oficial; registrar a URL.
- Não invente tempo. Sem medição, estime e marque `tempo_estimado`.
- Não misture operadoras sem marcar a operadora (afeta tarifa).
- Não commite dados brutos de terceiros (`datasets/raw/`).

## Quando algo não confirma

Marque o registro como `verificado_em: null` e liste no relatório de pendências. O Route Validator trata dado não verificado como lacuna.
