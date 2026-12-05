# Fatos do Dia 4 (fonte para o post e as imagens)

Trabalho de 04/12 (noite) e 05/12/2026. Entrega do MVP: 06/12/2026.

## Entregue
- Avaliação por regras: 16 cenários com gabarito (trajeto, baldeação, ambíguo, estação inexistente, continuação, ônibus, status, instrução maliciosa, falha de fonte).
- LLM-as-a-Judge com calibração: antes de confiar nas notas, o juiz avalia casos de resposta conhecida, com erros plantados. A ideia de calibrar veio de um comentário de um amigo no LinkedIn (não citar nome).
- API com streaming (Server-Sent Events): POST /conversa/stream.
- Tela: modelo final desenhado pelo dono no Figma e recriado; transformação em app Next.js EM ANDAMENTO.

## Medido (amostras pequenas)
- Avaliação real com o Nova 2 Lite, duas rodadas: 16 de 16 cenários aprovados nas regras; tempo médio por mensagem 1,4 s e 1,3 s.
- Mesmo com 16/16, a primeira rodada tinha um texto errado: "Embarque e desembre em Trianon-masp" (mandava embarcar no destino). As regras aprovaram e o juiz quase não viu (clareza 4, fundamentação 5). Quem achou foi a leitura manual.
- Calibração do juiz: 12 de 12 no conjunto inicial. Depois de acrescentar o erro real, ele deixou passar. Uma rubrica mais detalhada (v2) piorou: 2 erros perdidos. Foi descartada. Com o conjunto ampliado o juiz não passa na meta: as notas são sinal, não bloqueio.
- Correção: regra em código que barra mandar embarcar no destino; "desembre" é trocado por "desça".
- Streaming, uma medição local: cartão da rota em 1,1 s, resposta completa em 2,1 s.

## Lições
- "Tudo passou" não quer dizer que está certo.
- O prompt pede; o código garante.
- Juiz também precisa ser avaliado.

## Limites (não afirmar o contrário)
- O app ainda não está publicado. A tela nova ainda não terminou.
- Estações próximas e caminhos salvos não existem ainda.
- Uma rodada por configuração; o juiz é o mesmo modelo que escreve.
- Não afirmar status de linha em tempo real.

## Fontes no repositório
docs/avaliacoes/, docs/decisoes.md (ADR-016 proposta), backend/app/evaluation/, frontend/design/referencia/modelo-final.png

## Acréscimo (05/12)
- Limite da leitura humana: não dá para ler todas as respostas.
