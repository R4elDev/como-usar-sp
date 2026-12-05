---
name: avaliar-qualidade
description: Procedimento para criar cenários de avaliação, rodar avaliações determinísticas e LLM-as-a-Judge, e registrar métricas no Langfuse. Use ao adicionar cenário, mudar prompt ou modelo, ou investigar regressão de qualidade.
---

# Avaliar a qualidade das respostas

Avaliação não é opcional: é pilar do projeto e matéria dos posts. **Medir antes de afirmar.**

## Estrutura

```
datasets/avaliacao/
  cenarios.jsonl     um cenário por linha
backend/app/evaluation/
  deterministicas.py checagens por regra
  judge.py           LLM-as-a-Judge (rubrica judge-v1 em agents/prompts.py)
backend/avaliar.py   roda os cenários (sem custo; --real usa o Bedrock)
backend/calibrar.py  testa o juiz em datasets/avaliacao/calibracao.jsonl (tem custo; rode antes de confiar em notas e ao mudar rubrica ou modelo)
```

Cenário (proposta v0): `id`, `categoria`, `pergunta` (ou conversa), `esperado` (estações, linhas, tarifa, ou "deve dizer que não sabe"), `observacoes`.

## Categorias obrigatórias

Trajeto simples · com baldeação · multimodal · origem ou destino ambíguo · estação inexistente · informação insuficiente · pergunta de continuação · falha na fonte de dados · fora da cobertura geográfica · ônibus sem cobertura (se o GTFS estiver bloqueado).

## Passos

1. Adicione o cenário com resposta **esperada derivada do GTFS e da camada curada**, não de memória.
2. **Avaliações determinísticas** (rodam em todo teste, sem LLM): estações existem, linhas existem, conexões válidas, sentidos coerentes, tarifa igual à do motor, dados estruturados consistentes.
3. **LLM-as-a-Judge** (assíncrono ou em experimento, nunca no caminho crítico): clareza, relevância, completude, contextualização, fundamentação nos dados fornecidos, facilidade para iniciante. Nota de 1 a 5 com justificativa curta.
4. Rode e **registre** no Langfuse: nota, versão do prompt, modelo, tokens, custo e latência.
5. Compare com a execução anterior. Queda de qualidade ou salto de custo vira investigação, não detalhe.
6. Salve o resumo da rodada em `docs/avaliacoes/AAAA-MM-DD.md` (cenários, médias, piores casos, o que mudou).

## Métricas operacionais

Taxa de sucesso e de falha · latência média e p95 · tokens médios · custo médio por solicitação · taxa de uso de ferramentas · taxa de respostas "sem informação suficiente".

## Verificação

- Toda categoria obrigatória tem ao menos um cenário.
- O gabarito dos cenários vem do GTFS e da camada curada, nunca de memória.
- O judge é calibrado: separe 10 respostas, revise a nota à mão e veja se concorda antes de confiar nele.
- Números publicados em post vêm de uma rodada registrada.

## Não fazer

- Não use o mesmo modelo, com o mesmo prompt, para gerar e para julgar sem avisar a limitação.
- Não altere cenário para "passar". Se o cenário está errado, registre o motivo.
- Não publique média sem dizer quantos cenários há.
