---
name: registrar-decisao
description: Procedimento para registrar ou alterar uma decisão técnica como ADR em docs/decisoes.md. Use quando escolher uma tecnologia, definir uma fronteira de módulo, mudar escopo ou reverter algo já decidido.
---

# Registrar decisão (ADR)

Toda decisão que afeta arquitetura, dados, escopo ou processo vira um registro em `docs/decisoes.md`. É também matéria-prima dos posts do LinkedIn.

## Passos

1. Leia `docs/decisoes.md` e ache o **próximo número** (`ADR-NNN`). Hoje o último é o ADR-010.
2. Confirme com o usuário se a decisão é dele. Decisão já tomada não é rediscutida; mudança exige ele.
3. Escreva, nesta ordem:
   - `## ADR-NNN — Título curto`
   - **Data:** dia/mês/ano
   - **Contexto:** o problema e a restrição (prazo, dado, custo). Cite a fonte quando for fato.
   - **Decisão:** uma frase clara.
   - **Consequências:** o que melhora, o que piora, o que fica de dívida.
   - **Revisitar se:** o sinal concreto que faria mudar de ideia.
4. Se a decisão é visível ao público, atualize a tabela de decisões do `README.md`.
5. Se muda escopo, cobertura ou cronograma, atualize `CLAUDE.md` e `docs/arquitetura.md`.
6. Avise a Pena (veja `relatar-no-linkedin`) se for marco ou decisão de arquitetura.

## Alterar uma decisão antiga

- **Não apague nem reescreva** o ADR antigo. Adicione "Substituída pelo ADR-NNN" nele e crie o novo explicando o que mudou e por quê.
- Exceção: correção de fato ou ampliação no mesmo dia, indicada no campo Data (como no ADR-005).

## Verificação

- Um leitor sem contexto entende por que, não só o quê.
- Não há valor ou afirmação sem fonte quando é fato externo.
- README, CLAUDE.md e arquitetura não contradizem o ADR.
