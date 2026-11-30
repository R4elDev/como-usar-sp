---
name: ingerir-gtfs-sptrans
description: Procedimento para obter, validar e carregar o GTFS da SPTrans (ônibus, metrô e trem), ou declarar lacuna quando o acesso ou os termos de uso bloquearem. Use ao atualizar o feed ou trabalhar com a base de dados de transporte.
---

# Ingerir o GTFS da SPTrans

O GTFS é a **base única** do projeto (ADR-011). Fica no portal de desenvolvedores da SPTrans, **atrás de cadastro e login**. Os termos de uso e a licença ainda estão **não confirmados**.

## Passos

1. **O usuário baixa o feed.** Cadastro e login envolvem dados pessoais; o agente nunca digita credenciais por ele.
2. O zip é extraído em `datasets/raw/_sptrans_gtfs/`. A pasta `datasets/raw/` é ignorada pelo Git. Confirme com `git check-ignore -v datasets/raw/_sptrans_gtfs/stop_times.txt`.
3. **Termos de uso:** peça ao usuário o que o portal diz e registre em `docs/fontes-de-dados.md` (uso, cache, redistribuição) ou "não localizado". **Sem isso confirmado, o feed fica restrito ao uso local.**
4. **Valide o feed** antes de usar (use Python em modo isolado, `python -I`, porque são dados de terceiros):
   - arquivos obrigatórios presentes: `agency`, `stops`, `routes`, `trips`, `stop_times`, `calendar`;
   - registre os opcionais presentes e ausentes (`frequencies`, `shapes`, `fare_*`, `transfers`, `calendar_dates`, `feed_info`);
   - **atualidade:** data do feed (o `agency_url` traz um parâmetro `versao=DDMMAA`) e validade do `calendar` cobrindo hoje;
   - **integridade:** nenhum `stop_id` de `stop_times` ausente em `stops`; nenhuma viagem com rota inexistente; toda viagem com `stop_times`;
   - **modais:** contagem de rotas por `route_type` (3 ônibus, 2 trem, 1 metrô);
   - **tarifas:** leia `fare_attributes` e compare com `datasets/tarifas.json` (`atualizar-tarifas`).
5. **Entenda o modelo de horário.** O feed é por **frequência**: uma viagem-modelo por rota e sentido, mais `headway_secs` por faixa horária. O tempo de espera é média derivada do intervalo, não horário exato.
6. Converta para as estruturas do grafo, mantendo a **data do feed** em cada nó e aresta. Aplique a camada curada por cima (`curar-dataset-transporte`).
7. Registre no relatório a versão do feed e as contagens.
8. Commit **só do código e dos testes** de ingestão, mais um **fixture sintético** pequeno. Nunca o GTFS bruto.

## Resultado da validação de 30/11/2026

22.277 paradas · 1.367 rotas (1.351 ônibus, 7 trem, 9 metrô) · 2.268 viagens · 99.217 `stop_times` · 40.316 `frequencies` · 0 erros de integridade · calendário até 01/06/2027. Sem `transfers`, `calendar_dates` e `feed_info`. Detalhes em `docs/fontes-de-dados.md`.

## Atualizar o feed

Repita os passos 1, 2 e 4. Compare com a validação anterior: queda grande no número de rotas ou paradas, calendário vencido ou integridade quebrada **bloqueiam** a troca até investigar.

## Se bloquear

- Acesso negado, termos proíbem o uso ou feed vencido ou corrompido: acione o **plano B da ADR-011** (dataset curado para metrô e trem, ônibus como lacuna declarada).
- Ative a flag de cobertura correspondente e escreva um teste: perguntar sobre o modal sem cobertura devolve "não cobrimos isso agora", sem inventar linha.
- Registre uma ADR e avise a Pena (`relatar-no-linkedin`): é matéria de post.

## API Olho Vivo

Posição e previsão em tempo real **não são necessárias** para o MVP. Em 30/11/2026 a autenticação (`POST /Login/Autenticar`, com `Content-Length`, ou seja, corpo vazio) respondeu `false` com o token do portal. Se for usar: teste uma chamada real antes de codar contra ela.

## Segredos

- O token da Olho Vivo vai só para `.env` (`SPTRANS_OLHOVIVO_TOKEN`), que o Git ignora. Nunca em arquivo rastreado, prompt ou log.
- **Quem colar um token no chat o expõe** no histórico da conversa. Se isso acontecer, trate como exposto: gere outro no portal e troque no `.env`.

## Verificação

- `datasets/raw/` não aparece no `git status`.
- Nenhum token no repositório (`validar-antes-de-publicar`, passo 3).
- Os testes passam com o fixture sintético, sem depender do GTFS real.
