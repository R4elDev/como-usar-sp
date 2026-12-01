---
name: relatar-no-linkedin
description: Procedimento para transformar uma mudança significativa do projeto em rascunho de post do LinkedIn, escrito pela agente Pena. Use quando uma decisão de arquitetura, marco, erro com aprendizado, resultado de avaliação ou medida de custo e latência acontecer.
---

# Relatar no LinkedIn

A Pena (Codex) só escreve rascunhos em `build-in-public/`. **Nunca publica.** O usuário publica.

## O que merece post

- Decisão de arquitetura (com motivo e limites).
- Marco entregue, com evidência no repositório. Plano não é entrega.
- Erro e aprendizado.
- Resultado de avaliação, com cenário e limitações.
- Custo ou latência **medidos**, com contexto.

## Passos (Maestro)

1. Reúna os fatos: commits (`git log --oneline`), documentos alterados, números **com a fonte**.
2. Garanta que a Pena está pronta: `maestri check "Pena"` mostra o campo de entrada e o cwd em `...\build-in-public`. Se não, veja `delegar-no-maestri`.
3. Peça o post pelo Maestri, com: tema, fatos, arquivos-fonte (caminhos relativos `..\docs\...`) e a linha de retorno.
4. Espere o arquivo ser gravado. Confira com `git status`; se não apareceu, a causa quase sempre é permissão.
5. **Revise** o texto (veja Verificação) e peça ajustes à Pena.
6. Commit local `docs: post NN ...`. **Não faça push** sem o ok do usuário (`validar-antes-de-publicar`).
7. Avise o usuário que o rascunho está pronto e quais prints faltam.

## Publicação é manual (decisão do dono, 30/11/2026)

Não há automação de postagem no LinkedIn. O dono descartou o MCP (avaliados três; nenhum foi mantido instalado) e **publica ele mesmo**. O trabalho do projeto vai até deixar o post pronto para colar:

1. `post.md` revisado, sem marcadores de rascunho (`[CONFIRMAR]`).
2. A imagem-herói em `prints/hero.png` (1080x1350), uma por post.
3. Um aviso ao dono de que está pronto, com o caminho dos dois arquivos.

Nunca instale, registre ou rode ferramenta que publique em rede social em nome do dono sem pedido explícito dele.

## Formato (Pena)

```
build-in-public/posts/NN-titulo-curto/
  post.md            texto em português, até ~1500 caracteres
  prints/LEIAME.txt  lista dos prints a tirar (as imagens vêm depois)
```

- Tom: próximo, honesto, sem jargão exagerado. Primeira pessoa do desenvolvedor.
- Estrutura sugerida: gancho, o que aconteceu, a decisão ou descoberta, o porquê, próximo passo.
- Fontes factuais: só os arquivos do repositório.
- Marcar `[CONFIRMAR]` onde houver dúvida.

## Verificação

- Todo número e afirmação está em algum arquivo do repositório ou foi medido e registrado.
- "Não encontramos" nunca é escrito como "não existe".
- O app é descrito como planejado, não como pronto, até haver evidência.
- Sem chaves, tokens, e-mails, caminhos pessoais ou dados sensíveis. Os prints são recortes de documentos, sem terminal nem barra de endereço.
- Até ~1500 caracteres e um tema central.

## Não fazer

- A Pena não roda git, não altera código e não sai de `build-in-public/`.
- Não escreva post sobre algo que ainda é só intenção sem dizer isso.
