# Fatos do Dia 3 (fonte para o post e as imagens)

Planejado para 02/12/2026; concluído em 04/12/2026. Entrega do MVP: 06/12/2026.

## Entregue
- Grafo LangGraph da conversa: entender -> supervisor -> planejar -> tarifar -> validar -> responder (e informar). Código: backend/app/graphs/assistente.py
- Só "entender" e "responder" usam IA. Trajeto, tarifa, conferência e fontes são código.
- Amazon Bedrock respondendo com o modelo Nova 2 Lite (global.amazon.nova-2-lite-v1:0).
- Langfuse recebendo um trace por mensagem, agrupado por conversa, com endereço mascarado como [endereço].

## Medido em 04/12/2026 (uma conversa real de 2 mensagens; amostra pequena)
- "de Vila Madalena para a Sé": L2 até Paraíso, L1 até Sé, 23 min estimados, R$ 5,40.
- "e se for para o masp?": a origem foi lembrada; L2 até Trianon-Masp, 9 min, R$ 5,40.
- 4 chamadas ao modelo. Tokens entrada/saída: 341/53, 409/95, 468/62, 312/56. Tempo por chamada: 0,7 a 1,3 s.
- Custo ainda não calculado no Langfuse (modelo sem preço cadastrado).
- 69 testes passando.

## Erros e aprendizados
- O plano gratuito da AWS bloqueava o Bedrock. Já no plano pago, a primeira conta continuou respondendo "Operation not allowed", com 247 de 256 cotas por minuto do Bedrock zeradas (us-east-2). Em outra conta/projeto funcionou. A causa na primeira conta não foi confirmada pela AWS.
- Aumentar o tempo limite não resolvia: a recusa vinha em segundos.
- A IA real escreveu cores de linha ("verde", "azul") que não estavam nos dados enviados. Estavam certas, mas inventar dado é proibido: o prompt virou resposta-v2 e o código passou a rejeitar cor ou apelido de linha. O primeiro teste dessa trava falhou porque apagava nomes curtos no meio das palavras; foi corrigido.
- A máscara do Langfuse não alcança eventos de erro: um teste pegou o vazamento de endereço antes de qualquer envio real.

## Limites (não afirmar o contrário)
- Não há tela ainda. Não há busca por endereço nem ônibus na conversa. Não há status de linha em tempo real.
- A conferência do texto da IA não pega todo erro (estação ou horário inventado pode passar).

## Caminho de uma mensagem (para o diagrama)
Pessoa -> assistente (grafo) -> entender [IA no Bedrock] -> planejar/tarifar/validar [código e dados GTFS] -> responder [IA no Bedrock, texto conferido por código] -> pessoa. Cada passo é registrado no Langfuse, com endereços mascarados.
