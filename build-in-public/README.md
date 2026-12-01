# Relatos do Como Usar SP

Rascunhos de posts para acompanhar os 7 dias do projeto no LinkedIn. Nada nesta pasta implica publicação ou entrega concluída do app.

## Formato

Cada post ocupa uma pasta numerada em sequência, com um título curto:

```text
posts/
  01-dia-1-problema-e-escolhas/
    post.md
    prints/
      LEIAME.txt
```

- `post.md`: texto em português, com tom próximo e honesto, sem jargão exagerado e com até aproximadamente 1.500 caracteres.
- `prints/LEIAME.txt`: descrição das imagens e fontes dos recortes. Nos posts do Dia 1, `capa.png` e `print.png` são cards de 1200 × 1200 pixels, renderizados de HTML/CSS local e revisados visualmente.
- Use o próximo número disponível (`01`, `02`, ...). Um post deve ter um tema central e contexto suficiente para quem não acompanha o projeto.

## O que merece um relato

- **Decisão de arquitetura:** escolha, motivo, limites e condições para revisitar.
- **Marco entregue:** funcionalidade ou etapa concluída, com evidência documentada. Planejamento não conta como entrega.
- **Erro e aprendizado:** o que falhou, o que foi aprendido e qual ajuste foi registrado.
- **Resultado de avaliação:** cenário avaliado, resultado documentado e limitações.
- **Custo ou latência:** medidas registradas, com contexto; expectativas não devem aparecer como resultados medidos.

## Fontes e cuidados

Os arquivos autorizados como fontes factuais são, com caminhos relativos a esta pasta:

- `../README.md`
- `../docs/decisoes.md`
- `../docs/fontes-de-dados.md`
- `../docs/arquitetura.md`
- `../CLAUDE.md` e `../AGENTS.md` (escopo e instruções dos agentes).
- `../.claude/skills/*/SKILL.md` (nomes e descrições); para o relato do time, também o procedimento `delegar-no-maestri`.

Os HTMLs das seis imagens do Dia 1 ficam em `assets/cards/`, com template, CSS e gerador compartilhados. Os recortes são extraídos das fontes sem reescrita e têm apenas a sintaxe Markdown renderizada. Gerar os HTMLs não publica nada.

Não inventar números, métricas, resultados ou conclusões. Marcar com `[CONFIRMAR]` qualquer afirmação incerta. Distinguir decisão, plano, implementação e resultado observado. Se a pesquisa não encontrou uma fonte, relatar isso sem afirmar que ela não existe.

Não incluir chaves, tokens, credenciais, caminhos pessoais ou dados sensíveis, inclusive nos prints. Preferir recortes dos documentos e diagramas.

Este trabalho se limita a registrar relatos nesta pasta: sem alterar código do app, executar comandos git ou publicar conteúdo.
