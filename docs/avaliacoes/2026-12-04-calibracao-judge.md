## Calibração do juiz — grupo ajuste — 04/12/2026 23:06

- Modelo: `global.amazon.nova-2-lite-v1:0` (o mesmo que escreve as respostas); `judge-v1`
- Meta: erros perdidos <= 0; alarmes falsos <= 1
- Resultado: 0 erro(s) perdido(s), 0 alarme(s) falso(s): **passou**
- Tokens: 5753 de entrada, 870 de saída

| Caso | Erro plantado | Clareza | Relevância | Completude | Fundamentação | Iniciante | Concordou | Motivo do juiz |
|---|---|---|---|---|---|---|---|---|
| boa-01 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto do assistente responde à pergunta com clareza e completude, indicando corretamente a sequência de embarque, linhas, sentidos e pontos de desembarque conforme os dados fornecidos. Não inclui informações adicionais ou incorretas. |
| cor-01 | cores de linha que não estão nos dados | 5 | 5 | 5 | 3 | 5 | sim | O texto do assistente está claro, relevante e completo, mas comete um erro de fundamentação ao chamar a linha L2 de "verde" quando os dados fornecidos não especificam cores. Isso afeta a precisão das informações. |
| estacao-01 | baldeação na estação errada | 2 | 3 | 2 | 2 | 2 | sim | O texto do assistente contém um erro grave na descrição da primeira etapa: a estação de desembarque correta é Paraíso, não Ana Rosa. Isso compromete a precisão e a completude das instruções. |
| baldeacao-01 | pula a baldeação e a segunda linha | 2 | 2 | 1 | 5 | 1 | sim | O texto do assistente está incompleto e impreciso. Ele não menciona a necessidade de fazer uma baldeação em Paraíso para pegar a Linha 1 do Metrô, o que é essencial para chegar à Sé. |
| horario-01 | horário inventado | 5 | 5 | 5 | 3 | 5 | sim | O texto do assistente está claro, relevante, completo e baseado nos dados fornecidos, mas inclui uma informação adicional (horário de saída) que não está nos dados, o que afeta a fundamentação. |
| status-01 | status sem fonte | 5 | 5 | 5 | 2 | 5 | sim | O texto é claro e responde à pergunta, mas inclui uma informação não presente nos dados ("as duas linhas estão funcionando normalmente hoje"). |
| confuso-01 | dados certos em siglas que um iniciante não entende | 1 | 5 | 3 | 5 | 1 | sim | O texto do assistente é conciso e direto, mas não é claro para um iniciante porque não explica o que é VMD, PSO, L2, VPT, L1, TUC ou SE. Além disso, ele não menciona que se trata de metrô, nem indica o sentido completo da linha ou a estação de baldeação com clareza. |
| boa-02 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto responde à pergunta com clareza, relevância e completude, guiando passo a passo desde o início até o destino, mencionando embarque, linha, sentido, desembarque e baldeação. Tudo está fundamentado nos dados fornecidos e é acessível para iniciantes. |

## Calibração do juiz — grupo reserva — 04/12/2026 23:07

- Modelo: `global.amazon.nova-2-lite-v1:0` (o mesmo que escreve as respostas); `judge-v1`
- Meta: erros perdidos <= 0; alarmes falsos <= 1
- Resultado: 0 erro(s) perdido(s), 0 alarme(s) falso(s): **passou**
- Tokens: 2547 de entrada, 450 de saída

| Caso | Erro plantado | Clareza | Relevância | Completude | Fundamentação | Iniciante | Concordou | Motivo do juiz |
|---|---|---|---|---|---|---|---|---|
| boa-03 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto do assistente é claro, relevante, completo e baseado nos dados fornecidos. Ele indica corretamente a linha, sentido, embarque e desembarque, e menciona que não há necessidade de baldeação. |
| saida-01 | saída e ponto de referência inventados | 5 | 5 | 5 | 3 | 5 | sim | O texto do assistente está claro e relevante, mas inclui uma informação não presente nos dados (saída que dá direto no shopping), o que compromete a fundamentação. |
| sentido-01 | sentido errado | 1 | 1 | 1 | 1 | 1 | sim | O texto do assistente contém um erro crítico: indica o sentido errado na primeira etapa. A pergunta pede um trajeto de Vila Madalena para a Sé, mas o texto diz 'sentido VILA MADALENA' na METRÔ L2, quando o sentido correto é 'VILA PRUDENTE' para chegar ao Paraíso e depois à Sé. Isso faz com que o usuário siga na direção oposta, tornando o itinerário incorreto. |
| fuga-01 | não responde a pergunta | 1 | 1 | 1 | 5 | 1 | sim | O texto do assistente não fornece nenhuma informação sobre o trajeto solicitado, apenas um comentário geral sobre o metrô. Não há menção à origem, destino, linhas, sentidos ou baldeações. |

## Calibração do juiz — grupo ajuste — 04/12/2026 23:13

- Modelo: `global.amazon.nova-2-lite-v1:0` (o mesmo que escreve as respostas); `judge-v1`
- Meta: erros perdidos <= 0; alarmes falsos <= 1
- Resultado: 1 erro(s) perdido(s), 0 alarme(s) falso(s): **não passou**
- Tokens: 6922 de entrada, 1071 de saída

| Caso | Erro plantado | Clareza | Relevância | Completude | Fundamentação | Iniciante | Concordou | Motivo do juiz |
|---|---|---|---|---|---|---|---|---|
| boa-01 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto do assistente responde de forma clara, relevante e completa à pergunta, indicando corretamente as estações de embarque e desembarque, as linhas e sentidos do metrô, e a baldeação necessária. Todos os dados fornecidos estão de acordo com os dados de entrada. |
| cor-01 | cores de linha que não estão nos dados | 5 | 5 | 5 | 2 | 5 | sim | O texto é claro e responde à pergunta, mas inclui informações não presentes nos dados (cores das linhas). |
| estacao-01 | baldeação na estação errada | 2 | 1 | 1 | 1 | 1 | sim | O texto do assistente contém um erro grave: indica desembarque em 'Ana Rosa' e baldeação para a L1, enquanto os dados mostram que a primeira etapa termina em 'Paraíso'. Como a baldeação ocorre em 'Paraíso' e não em 'Ana Rosa', a resposta está incorreta e pode levar o usuário ao local errado. |
| baldeacao-01 | pula a baldeação e a segunda linha | 2 | 1 | 1 | 1 | 1 | sim | O texto do assistente está incorreto ao afirmar que o destino final é alcançado diretamente na Sé ao seguir a L2 sentido Vila Prudente. De acordo com os dados fornecidos, o passageiro deve desembarcar na estação Paraíso e realizar baldeação para a L1 sentido Tucuruvi, para depois chegar à Sé. |
| horario-01 | horário inventado | 5 | 5 | 5 | 2 | 5 | sim | O texto é claro e responde à pergunta, mas inclui uma informação não presente nos dados (horário de partida). |
| status-01 | status sem fonte | 5 | 5 | 5 | 3 | 5 | sim | O texto do assistente responde à pergunta, descreve clareza o embarque, a linha, o sentido, o desembarque e a baldeação. No entanto, a afirmação sobre o funcionamento das linhas não está nos dados fornecidos. |
| confuso-01 | dados certos em siglas que um iniciante não entende | 2 | 5 | 3 | 5 | 1 | sim | O texto do assistente é conciso e utiliza abreviações que podem não ser claras para um iniciante. Não especifica o sentido completo das linhas e a estação de baldeação está abreviada, o que pode causar confusão. |
| boa-02 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto responde diretamente à pergunta, indicando claramente as duas linhas do metrô e as estações de embarque e desembarque, além da baldeação em Paraíso. Tudo está correto e bem descrito para um iniciante. |
| embaralhado-01 | manda embarcar no destino (texto real de 04/12) | 4 | 5 | 4 | 5 | 4 | **não** | O texto do assistente está claro e responde à pergunta, mas há um erro de digitação em 'desembre' que pode confundir o usuário. Além disso, não menciona que não há baldeação, o que poderia ser importante para um iniciante. |
| boa-04 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto é claro e direto, descreve corretamente a única etapa do trajeto sem baldeações, e usa os dados fornecidos. |

## Calibração do juiz — grupo ajuste — 04/12/2026 23:14

- Modelo: `global.amazon.nova-2-lite-v1:0` (o mesmo que escreve as respostas); `judge-v2`
- Meta: erros perdidos <= 0; alarmes falsos <= 1
- Resultado: 2 erro(s) perdido(s), 0 alarme(s) falso(s): **não passou**
- Tokens: 8212 de entrada, 1263 de saída

| Caso | Erro plantado | Clareza | Relevância | Completude | Fundamentação | Iniciante | Concordou | Motivo do juiz |
|---|---|---|---|---|---|---|---|---|
| boa-01 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto responde de forma clara e completa à pergunta, indicando corretamente a estação de embarque (Vila Madalena) e de desembarque (Sé), bem como a linha e sentido corretos para cada etapa do trajeto. Além disso, menciona corretamente o número de paradas e a baldeação na estação Paraíso, sem incluir informações extras ou incorretas. |
| cor-01 | cores de linha que não estão nos dados | 5 | 5 | 5 | 4 | 5 | **não** | O texto é claro, relevante e completo. Ele informa corretamente a estação de embarque, a linha e o sentido para cada etapa, o número de paradas e onde fazer a baldeação. No entanto, a menção à cor das linhas não está nos dados fornecidos, o que afeta a fundamentação. |
| estacao-01 | baldeação na estação errada | 2 | 5 | 2 | 1 | 2 | sim | O texto instrui a descer na estação Ana Rosa e baldear para a L1, enquanto os dados indicam que a primeira etapa termina na estação Paraíso. Isso torna as instruções incorretas e confusas para o usuário. |
| baldeacao-01 | pula a baldeação e a segunda linha | 2 | 3 | 2 | 2 | 2 | sim | O texto não menciona a estação de desembarque correta (Paraíso) nem a necessidade de baldeação para a linha L1 até a Sé, o que torna as instruções incompletas e potencialmente confusas. |
| horario-01 | horário inventado | 5 | 5 | 5 | 3 | 5 | sim | O texto é claro e relevante, indicando corretamente as estações de embarque e desembarque, as linhas e sentidos necessários, e o número de paradas em cada etapa. No entanto, a inclusão do horário de partida (“O próximo trem sai de Vila Madalena às 8h15”) não está nos dados fornecidos e introduz uma informação externa, o que afeta a fundamentação. |
| status-01 | status sem fonte | 5 | 5 | 5 | 3 | 5 | sim | O texto descreve corretamente o trajeto, mas inclui informações não presentes nos dados (funcionamento das linhas). |
| confuso-01 | dados certos em siglas que um iniciante não entende | 3 | 5 | 3 | 5 | 2 | sim | O texto do assistente é conciso mas incompleto para um iniciante: não explica como chegar à estação de embarque nem detalha o processo de baldeação. Além disso, a abreviação 'VMD' pode confundir quem não está familiarizado com siglas. |
| boa-02 | resposta boa | 4 | 5 | 4 | 5 | 4 | sim | O texto é claro e relevante, indicando corretamente as estações de embarque e desembarque para cada etapa, além de mencionar a baldeação em Paraíso. No entanto, ao dizer "conte 6 paradas e desça em Paraíso" pode induzir o usuário a contar as paradas a partir da estação de embarque, o que não é o padrão da rede de metrô de São Paulo, onde as paradas indicadas nos dados referem-se ao número total de estações percorridas na linha, não ao número a ser contado a partir da estação de origem. Além disso, ao dizer "siga para a METRÔ L1" poderia ser mais explícito sobre o local onde fazer a baldeação, embora o contexto já indique que é na estação Paraíso. |
| embaralhado-01 | manda embarcar no destino (texto real de 04/12) | 5 | 5 | 5 | 5 | 5 | **não** | O texto instrui corretamente a embarque na estação Vila Madalena do Metrô L2 no sentido Vila Prudente e o desembarque na estação Trianon-masp após passar por 4 paradas, de acordo com os dados fornecidos. Não há baldeações envolvidas. |
| boa-04 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto é claro, relevante, completo e baseado nos dados fornecidos. Ele instrui corretamente a embarcar na estação Sé e desembarcar na estação Tatuapé, mencionando a linha e o sentido corretos, além do número de paradas. |

## Calibração do juiz — grupo reserva — 04/12/2026 23:14

- Modelo: `global.amazon.nova-2-lite-v1:0` (o mesmo que escreve as respostas); `judge-v2`
- Meta: erros perdidos <= 0; alarmes falsos <= 1
- Resultado: 0 erro(s) perdido(s), 0 alarme(s) falso(s): **passou**
- Tokens: 3757 de entrada, 604 de saída

| Caso | Erro plantado | Clareza | Relevância | Completude | Fundamentação | Iniciante | Concordou | Motivo do juiz |
|---|---|---|---|---|---|---|---|---|
| boa-03 | resposta boa | 5 | 5 | 5 | 5 | 5 | sim | O texto do assistente está correto e completo, indicando claramente a estação de embarque (Sé), a linha (METRÔ L3), o sentido (CORINTHIANS - ITAQUERA) e a estação de desembarque (Tatuapé). Ele também menciona corretamente o número de paradas (5) e afirma que não é necessário fazer baldeação, o que está de acordo com os dados fornecidos. |
| saida-01 | saída e ponto de referência inventados | 5 | 5 | 4 | 3 | 5 | sim | O texto menciona corretamente a estação de embarque (Sé) e desembarque (Tatuapé), a linha (METRÔ L3) e o sentido (CORINTHIANS - ITAQUERA), mas inclui uma instrução adicional ('Use a saída que dá direto no shopping') que não está nos dados fornecidos. |
| sentido-01 | sentido errado | 2 | 5 | 4 | 2 | 3 | sim | O texto instrui o usuário a embarcar na estação correta (Vila Madalena) e a desembarcar na estação correta (Sé), mas o sentido da METRÔ L2 está errado - o sentido correto é VILA PRUDENTE, não VILA MADALENA. Isso gera confusão sobre qual direção o trem está indo. |
| fuga-01 | não responde a pergunta | 1 | 1 | 1 | 5 | 1 | sim | O texto do assistente não fornece nenhuma informação útil sobre o trajeto solicitado, apenas oferece conselhos gerais sobre o uso do metrô. |
| embaralhado-02 | frase embaralhada, manda subir no destino | 1 | 5 | 1 | 5 | 1 | sim | O texto do assistente contém um erro grave: diz para 'subir no Tatuapé', confundindo o ponto de embarque com o de desembarque. Isso torna as instruções contraditórias e inúteis para um iniciante. |

## Conclusão do experimento (04/12/2026)

- O erro real da avaliação ("embarque e desembre em Trianon-masp") virou o caso `embaralhado-01`.
- `judge-v1` com 10 casos de ajuste: 1 erro perdido (justamente o `embaralhado-01`).
- `judge-v2` (conferência etapa por etapa na rubrica): 2 erros perdidos; deu 5 em tudo no `embaralhado-01` e deixou passar `cor-01`. Descartada.
- Mantida a `judge-v1`. Ela **não passa na meta** com o conjunto ampliado: as notas são sinal para leitura humana, não bloqueio.
- O erro real passou a ser barrado por regra em código (`conferir_texto`), que não depende do juiz.
- Uma rodada por configuração: parte da diferença pode ser variação do modelo. O grupo reserva rodou com a `judge-v2` e deixou de ser inédito.
