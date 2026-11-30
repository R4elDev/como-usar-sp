---
name: ingerir-gtfs-sptrans
description: Procedimento para obter, validar e carregar o GTFS de ônibus da SPTrans, ou declarar a lacuna quando o acesso ou os termos de uso bloquearem. Use ao trabalhar com dados de ônibus.
---

# Ingerir o GTFS da SPTrans

O GTFS fica no portal de desenvolvedores da SPTrans, **atrás de cadastro e login**. Licença e atualização estão **não confirmadas**. Esta skill existe para tratar isso com honestidade.

## Passos

1. **Pare e peça ao usuário** o cadastro: criar conta no portal de desenvolvedores, confirmar por e-mail e criar o aplicativo para obter o token. São dados pessoais, então o usuário faz isso. O agente nunca digita credenciais por ele.
2. O token vai para `.env` (`SPTRANS_OLHOVIVO_TOKEN`). Nunca para arquivo rastreado, prompt ou log.
3. O usuário (ou o fluxo autorizado) baixa o zip para `datasets/raw/gtfs-sptrans/`. Essa pasta é ignorada pelo Git.
4. **Leia os termos de uso** do portal. Registre em `docs/fontes-de-dados.md`: o que permite (uso, cache, redistribuição) ou "não localizado".
5. Valide o feed antes de usar:
   - arquivos obrigatórios presentes (`agency`, `stops`, `routes`, `trips`, `stop_times`, `calendar`);
   - `stop_times` e `frequencies`: registre o que existe;
   - data de validade (`calendar`/`feed_info`) cobre hoje;
   - contagens (paradas, linhas) registradas no relatório.
6. Converta para as estruturas do grafo, mantendo `fonte` e a data do feed em cada nó e aresta.
7. Registre a versão do feed (data) e carregue.
8. Commit **só do código e dos testes** de ingestão e de um pequeno **fixture sintético** para teste. Nunca o GTFS bruto.

## Se bloquear

- Acesso negado, termos proíbem o uso ou o feed está vencido: **ônibus viram lacuna declarada.**
- Ative a flag de cobertura (`cobertura.onibus = false`) e escreva um teste: perguntar de ônibus devolve "não cobrimos ônibus agora", sem inventar linha.
- Registre uma ADR e avise a Pena (é matéria de post: erro e aprendizado).

## API Olho Vivo

Posição e previsão em tempo real **não são necessárias** para o MVP. Se usar: autenticação por token e `POST /Login/Autenticar`, HTTPS, limites não confirmados. Teste uma chamada real antes de codar contra ela.

## Verificação

- `datasets/raw/` não aparece no `git status`.
- Nenhum token no repositório (`validar-antes-de-publicar`, passo 3).
- Os testes passam com o fixture sintético, sem depender do GTFS real.
