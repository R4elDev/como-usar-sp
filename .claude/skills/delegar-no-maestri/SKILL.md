---
name: delegar-no-maestri
description: Procedimento para passar trabalho a outro agente do projeto pelo Maestri (Farol, Trilho, Bússola, Pena). Use sempre que for delegar pesquisa, curadoria, redação de posts ou qualquer tarefa a outro agente, e quando um agente ficar travado num pedido de permissão.
---

# Delegar no Maestri

Regra do projeto: **todo agente aparece no Maestri.** Não use a ferramenta Agent interna para delegar.

## Passos

1. `maestri list`. Se já existe agente com o papel, **reuse**. Só recrute se ninguém cobrir a tarefa.
2. Se precisar recrutar: `maestri preset list`, depois `maestri recruit "Codinome" --preset "<preset>"`. Use `--dir` quando o agente precisar gravar em uma pasta específica (veja Armadilhas).
3. Escreva o prompt **autocontido**: contexto do projeto em uma frase, tarefa, o que NÃO fazer, formato da resposta, regras de fonte e a linha de retorno.
4. Termine **todo** prompt com: `Quando terminar, responda com: maestri ask "O cara" "<resultado completo>"`.
5. Envie com `maestri ask` em segundo plano (`run_in_background`) com timeout de 10 min. Para vários agentes ao mesmo tempo, `maestri ask --batch '{...}'`.
6. **Não reenvie** o prompt se o tempo esgotar. Use `maestri check "Nome"` e espere.
7. Leia o resultado e **confira** antes de usar (veja Verificação).

## Quem faz o quê

| Agente | Preset | Papel |
|---|---|---|
| Farol, Trilho, Bússola | Claude Haiku | Pesquisa e tarefas delimitadas |
| Pena | Codex | Só relata em `build-in-public/` (cwd em `build-in-public`) |
| Traço | Codex | Design dos posts e lettering (cwd em `build-in-public`) |
| Mural | Codex | Estrutura do blog, repositório separado `como-usar-sp-blog` |
| Bolso | Codex | Versão mobile do blog (cwd no repositório do blog) |

**Regra do dono: design sempre com Codex.** Qualquer tarefa de design (imagem de post, lettering, visual, layout, animação visual, mobile) vai para um agente Codex. Não use Claude para design.

## Verificação

- Fato crítico (tarifa, licença, endereço, termos) vindo de Haiku **não vira decisão** sem conferência em fonte independente. Haiku marca `NÃO CONFIRMADO`; trate isso como lacuna, não como fato.
- Confira arquivos gravados com `git status` e leia o conteúdo antes de commitar.
- Pesquisa não escreve arquivos. Só o agente com tarefa de escrita grava, e só na pasta dele.

## Quando um agente trava num pedido de permissão

1. `maestri check "Nome"` e leia o **comando completo**, não só o aviso.
2. Aprove (`maestri ask "Nome" --raw "1\n"`) **somente** se o comando é exatamente o que você delegou e é pontual.
3. **Não aprove** decisões persistentes ou de segurança (confiar numa pasta, "não perguntar de novo", mudar configuração). Pergunte ao usuário.
4. Nunca escolha a opção "não perguntar de novo" por conta própria.

## Armadilhas já vistas

- **Sandbox do Codex:** só grava no diretório onde foi iniciado. Se a pasta de trabalho muda, reinicie no lugar com `maestri recruit --preset "Codex" --replace "Pena" --dir "<pasta>"` e peça ao usuário para aprovar a confiança na pasta.
- **Codex se atualiza sozinho** na primeira abertura e pede reinício. Se o terminal cair no PowerShell, o prompt é colado lá e falha no parser. Reabra com `codex` antes de enviar o briefing.
- Terminal do agente demora a ficar pronto: confirme com `maestri check` que apareceu o campo de entrada antes do primeiro `ask`.
- `maestri check` mostra só o fim da tela. Para saber o que de fato foi gravado, olhe o disco.

## Não fazer

- Não passe segredos, tokens ou dados pessoais em prompts.
- Não deixe agente rodar `git push`. Publicar é decisão do usuário.
- Não interrompa agente que ainda está trabalhando.
