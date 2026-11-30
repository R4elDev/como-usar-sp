---
name: validar-antes-de-publicar
description: Checklist obrigatório antes de qualquer git push, criação de repositório, release ou publicação de conteúdo. Use sempre, porque o repositório é público.
---

# Validar antes de publicar

O repositório `R4elDev/como-usar-sp` é **público**. O que vai para o GitHub fica indexado e copiável, mesmo se apagado depois.

## Passos

1. **Ok do usuário.** Publicar exige ok explícito nesta conversa para este push. Ok anterior não vale para outro.
2. `git status` limpo ou com mudanças esperadas. Leia `git diff --stat`.
3. **Segredos e dados pessoais**, em todos os arquivos rastreados:
   ```bash
   git grep -nEi "$USERNAME|gmail|hotmail|C:\\\\Users|OneDrive|AKIA[0-9A-Z]{12}|sk-[A-Za-z0-9]{20}|secret_key=.+|password=.+|token=.+" -- .
   ```
   `$USERNAME` é o usuário local do sistema (o nome dele não deve estar escrito em nenhum arquivo). Resultado esperado: nada, exceto esta própria linha da skill. Se achar, **pare**, remova e investigue o histórico.
4. Confirme que `.env` não está rastreado: `git ls-files | grep -E "^\.env$"` deve vir vazio. Só `.env.example` entra, com valores vazios.
5. `datasets/raw/` e dados brutos de terceiros **não** estão rastreados.
6. `docker compose config -q` passa.
7. Testes e linter passam, quando já existirem.
8. Docs coerentes: README, `CLAUDE.md` e `docs/` não se contradizem (cobertura, decisões, cronograma).
9. Mensagem de commit descreve o porquê e termina com a linha de coautoria combinada para a sessão.
10. Autor do commit: mostre `git log --format='%an <%ae>' | sort -u`. O e-mail aparece publicamente. Avise o usuário se for pessoal.
11. Só então `git push`. Depois confirme com `gh repo view` ou o link.

## Verificação

- Nada do passo 3 apareceu.
- O usuário viu o resumo do que vai subir.

## Não fazer

- Não use `--force` nem reescreva histórico publicado sem pedido explícito.
- Não pule o passo 3 porque "só mudei docs".
- Não publique rascunho de post: a publicação no LinkedIn é do usuário.
