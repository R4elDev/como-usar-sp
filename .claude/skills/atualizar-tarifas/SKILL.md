---
name: atualizar-tarifas
description: Procedimento para atualizar datasets/tarifas.json e o motor determinístico de cálculo de tarifas e integrações. Use quando houver reajuste, nova regra de integração, novo produto de bilhete ou valor não confirmado.
---

# Atualizar tarifas

Tarifa é **código determinístico**. A LLM nunca calcula; só explica o resultado.

## Estrutura (`datasets/tarifas.json`)

Cada valor tem: `chave`, `valor_brl`, `fonte_url`, `vigente_desde`, `verificado_em`. Regras de integração ficam em campos estruturados (janela em horas, máximo de embarques por modal), não em texto livre.

Valores reconferidos em 02/12/2026 na página oficial (vigentes desde 06/01/2026): ônibus comum 5,30, estudante 2,65, vale-transporte 5,82; metrô e trem comum 5,40, estudante 2,70, vale-transporte 5,92; integração 9,38 (comum), 5,35 (estudante) e 11,32 (vale-transporte). A integração comum permite até 3 embarques de ônibus em 3 horas mais 1 de metrô/trem nas primeiras 2 horas; com vale-transporte, 1 ônibus. O `fare_attributes.txt` do GTFS confirma o unitário comum em 5,40 e traz ônibus + metrô + CPTM em 14,68, valor que a página da SPTrans não lista e o código não usa.

## Passos

1. Fonte **oficial** primeiro: `https://www.sptrans.com.br/historico-de-tarifas/` (ônibus e integração) e páginas da operadora para trens. Anote a data de atualização da página.
2. Confirme em segunda fonte independente (notícia de veículo confiável). Divergência: vale a oficial, e registre a divergência.
3. Atualize os valores, `vigente_desde` e `verificado_em`. Valor anterior vai para um histórico (não apague).
4. **Não misture** produtos da CPTM com os da SPTrans. Cada um tem tabela própria (bilhete 24h e mensal diferem).
5. Atualize ou crie os testes: um caso por regra (viagem simples, ônibus + metrô com integração, fora da janela de tempo, vale-transporte, estudante).
6. Rode os testes. Atualize `docs/fontes-de-dados.md` com a data da fonte.
7. Commit: `data: tarifas vigentes desde DD/MM/AAAA`.

## Verificação

- Todo valor tem fonte e data.
- Testes cobrem cada regra de integração e passam.
- Nenhuma resposta do assistente traz tarifa sem a data da tabela.

## Cuidados

- Reajuste costuma ocorrer em janeiro. Reveja no início de cada ano.
- Janelas de tempo, produtos Madrugador e vale-transporte geram erro fácil de valor. Teste cada um.
- Valor não confirmado fica como `null` com nota, e o assistente diz que não sabe.
