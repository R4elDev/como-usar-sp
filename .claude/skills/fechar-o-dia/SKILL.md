---
name: fechar-o-dia
description: Rotina de encerramento de cada dia do cronograma de 7 dias. Use quando as entregas do dia parecerem concluídas, para verificar o critério de pronto, atualizar documentos, pedir o post e preparar a publicação.
---

# Fechar o dia

## Passos

1. Abra a tabela de cronograma do `CLAUDE.md` e leia **"Pronto quando"** do dia.
2. Para cada critério, produza **evidência**: um comando que passa, um arquivo existente, um trace visível. "Acho que está feito" não conta.
3. Rode os sensores que já existirem: testes (`pytest`, `vitest`), linter, `docker compose config -q`.
4. Liste o que **não** ficou pronto e diga o motivo. Pendência não finge ser entrega.
5. Registre decisões do dia que faltam (`registrar-decisao`).
6. Atualize o que mudou: `README.md` (status e cronograma), `CLAUDE.md`, `docs/`.
7. Peça o post do dia à Pena (`relatar-no-linkedin`), com fatos e números medidos.
8. Revise o diff e faça os commits locais, um por assunto.
9. Rode `validar-antes-de-publicar` e **mostre o resumo ao usuário**. Push só com ok.
10. Escreva o plano do dia seguinte: o que entra, o que depende do usuário (cadastros, chaves) e riscos.

## Verificação

- Cada critério do dia tem evidência anotada.
- O README não afirma nada que ainda não existe.
- O usuário sabe o que ficou pendente e o que precisa fazer.

## Se o dia atrasar

Não corte qualidade em silêncio. Aplique o teste do escopo: o item é necessário para algum critério de conclusão do MVP? Se não, vai para a v2. Se sim, pergunte ao usuário o que trocar. Registre a mudança de cronograma.
