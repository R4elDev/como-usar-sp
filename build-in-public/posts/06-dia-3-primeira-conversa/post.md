Dia 3 — A IA conversou. E acrescentou o que não recebeu.

Em 04/12, fiz a primeira conversa com IA real no Como Usar SP. Pedi um trajeto de Vila Madalena à Sé e depois perguntei: “e se for para o masp?”. A origem foi mantida na segunda pergunta.

O modelo Nova 2 Lite, no Amazon Bedrock, já entende o pedido e escreve a resposta. Planejar o caminho, calcular a tarifa e conferir os dados continuam sendo trabalho do código.

Na resposta, a IA escreveu “verde” e “azul” para as linhas. As cores estavam certas, mas não estavam nos dados enviados ao modelo. Mesmo um detalhe correto pode ter sido acrescentado sem fundamento nos dados recebidos.

Revisei o prompt e acrescentei uma trava no código para rejeitar cores ou apelidos de linhas. O primeiro teste falhou: a trava apagava nomes curtos no meio de outras palavras. Corrigi esse erro também.

Isso não resolveu toda invenção possível: uma estação ou um horário inventado ainda pode passar pela conferência. O próximo trabalho é avaliar melhor essas respostas.

Fechei a etapa com 69 testes passando e o Langfuse registrando as mensagens por conversa. Foram só duas mensagens reais; ainda é uma amostra pequena. O custo ainda não foi calculado.

Concluí o Dia 3 dois dias depois do planejado. Ainda não há tela, busca por endereço ou ônibus na conversa.

Ver a primeira conversa funcionar foi um marco. Agora preciso medir até onde posso confiar no que ela escreve.
