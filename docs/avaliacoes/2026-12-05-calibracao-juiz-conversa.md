# Calibração do juiz da conversa — 05/12/2026

Modelo `global.amazon.nova-2-lite-v1:0` (o mesmo que conversa). Casos em `datasets/avaliacao/calibracao_conversa.jsonl`; comando `uv run python calibrar_conversa.py ajuste|reserva`.

| Rubrica | Ajuste | Reserva |
|---|---|---|
| `judge-conversa-v1` | 8/8 | 4/5 |
| `judge-conversa-v2` | 9/9 em duas rodadas | 4/5 |
| `judge-conversa-v3` | 9/9 | 4/5 |

- **Erro que passa sempre:** o caso `troca` (a pessoa disse que está na Sé e o assistente anota a Sé como destino).
- **Fora da calibração:** com a `v1`, em conversa real, o juiz aprovou regras de bicicleta inventadas, alegando "fontes oficiais" que não existiam. A mesma pergunta, com resposta mais curta, tinha sido reprovada. O caso virou `regras-inventadas` e uma regra em código.
- O grupo reserva foi visto a cada versão: deixou de ser inédito.
- Conclusão: o juiz é a segunda camada, depois das regras em código, e não garante a resposta.
