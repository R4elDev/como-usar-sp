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

## Publicar pelo MCP do LinkedIn (só o Maestro, só com ok do usuário)

O servidor `linkedin` (`C:\dev\tools\linkedin-mcp`, fixado no commit `d580c695`, modo stdio, API oficial) está registrado no escopo local. Regras:

1. `linkedin_create_post` está em **ask** (sempre pergunta) e **nunca** vai para allow. `linkedin_delete_post`, `linkedin_comment_on_post` e `linkedin_react_to_post` estão **negadas**.
2. Antes de chamar a ferramenta, mostre ao usuário o **post exato**: texto final (sem `[CONFIRMAR]`), caminho da imagem, `visibility` e `alt text`. Espere um "publica" explícito para **aquele** post.
3. Imagem: só caminho absoluto de arquivo em `build-in-public\posts\NN-...\prints\` (uma imagem por post). Nunca outro caminho nem URL.
4. Confirme o resultado devolvido (id e URL do post) e avise o usuário.
5. Nunca use o modo `http` do servidor, nunca rode `npx` para ele e não atualize o clone sem nova auditoria.
6. O token de acesso vive em `~/.config/linkedin-mcp/token.json`. Não o leia, não o copie e não o cole em prompt.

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
