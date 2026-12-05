# Tela Como Usar SP

`TelaConversa` é a fronteira cliente. Consome `useConversa`, guarda apenas o rascunho visual e coordena foco, nova conversa e repetição. Não há chamada de rede em componentes. A página e o layout continuam componentes de servidor; Poppins e Pangolin são carregadas com `next/font/google` e servidas pelo app.

- `Lateral`, `NovaConversa`, `Recentes`: navegação e conversas guardadas pelo hook, que reabrem sem reenviar a pergunta; menu mobile nativo recolhido. O formato vem da camada de regras.
- `BoasVindas`, `Mascote`, `CartaoAcao`: composição inicial do modelo final. `Mascote` permanece montado também na conversa, com etiqueta “Como Usar SP”. Os cartões ativos preenchem e focam o campo; estações próximas e caminhos salvos estão identificados como em breve.
- `LinhasDecorativas`: três paths e sete círculos, com os IDs do protótipo. Uma única escala mantém as estações redondas; a folga horizontal vira espaço e extensão dos segmentos até as bordas.
- `CampoMensagem`: controle HTML real, limite compartilhado `LIMITE_DA_MENSAGEM`, Enter envia, Shift+Enter permite outra linha e composição de texto é respeitada. Borda de 2 px, sombra, foco explícito, texto de 20 px e botão com estados distintos.
- `Conversa`, `CartaoTrajeto`, `TextoResposta`: frase curta e cartão compacto em destaque; explicação, aviso, observações, fontes e data ficam em “Ver detalhes”, fechado por padrão. `apresentar` e `caminhadaApos` vêm de `features/conversa/resumo.ts`, sem alteração da regra. Andamento usa `aria-live`; rotas parciais e finais compartilham o cartão. Tarifa nula continua visível como não confirmada e omite valores, inclusive mínimo. Apenas links HTTP(S) são aceitos; negrito e quebras são tratados com elementos React e texto escapado.

As três artes estão em `public/marca/`, copiadas sem alteração do protótipo. O app não usa paths para texto nem inclui os exemplos estáticos de Recentes. As cores das linhas da tela inicial são decorativas.

## Verificação da base Next

`npm test` (8 testes), `npm run typecheck`, `npm run lint` e `npm run build` passaram. Sem pacotes novos ou mudanças em configurações, hook, regras, serviços, tipos, proxy ou testes.

Conferência no navegador em 1440×900, 1444×1066, 1366×768, 1920×1080 e 390×844: sem barra horizontal, estações redondas, IDs preservados, zero animações, fontes reais e atalhos dos cartões funcionando. Contraste medido no campo: placeholder **7,08:1**, texto **16,24:1**, contra fundo branco. Títulos e subtítulos dos três cartões têm o mesmo tamanho em cada resolução.

Com a API simulada já disponível na porta 8000, foi enviada a pergunta `de Vila Madalena para Sé`. Conferidos: resposta final, cartão de duas etapas, fonte e data da tarifa, persistência em Recentes, nova conversa e repetição. A simulação terminou rápido demais para observar os estados intermediários entre capturas; a renderização do cartão parcial foi verificada separadamente. Também foram conferidos negrito seguro, escape de HTML, tarifa não confirmada e bloqueio de URL com protocolo inseguro, sem introduzir dados de teste no app.

Capturas em `design/png/`: `next-1440x900.png`, `next-390x844.png` e `next-conversa-1440x900.png`. A captura de conversa mostra o início da conversa; o cartão completo e suas fontes são acessíveis pela rolagem normal da área de mensagens.

O conteúdo e os balões do chat continuam provisórios. A primeira transição está descrita abaixo; as próximas animações aguardam especificação do dono.

## Primeira animação: início → conversa

| Antes | Depois | Motivo |
| --- | --- | --- |
| Mascote desmontava ao enviar | A mesma imagem desliza e encolhe até o topo central; etiqueta arredondada “Como Usar SP” | Manter continuidade e presença durante toda a conversa |
| Cabeçalho textual no topo | Mascote pequeno e etiqueta, sem cabeçalho visível ou texto no canto | O personagem assume o topo |
| Título, cartões e linhas sumiam imediatamente | Conteúdo fica montado e se dissolve por opacidade, com escalonamento e pequena redução das estações/cartões | Saída gradual sem atrasar a mensagem |
| Campo mudava de layout | O mesmo formulário percorre o deslocamento por `transform`, mantendo tamanho e foco | Evitar salto, distorção ou perda do rascunho |
| Área de mensagens começava abaixo do cabeçalho | Mensagens rolam sob uma máscara de esmaecimento, atrás do mascote fixo | Proteger o personagem e suavizar a passagem do texto |

A transição de ida usa até **820 ms**; “Nova conversa” retorna em **360 ms**. As três linhas saem com atrasos de 140/210/280 ms; as estações saem em sequência; os cartões têm atrasos de 60/135/210 ms. Etiqueta aparece depois do início do deslocamento. Só `transform` e `opacity` são animados. Camadas inativas recebem `inert` e `aria-hidden`; os IDs dos paths, círculos, campo e imagem permanecem.

Nenhum temporizador controla o envio: a troca visual deriva das mensagens do hook. Pedido de rede, mensagem e andamento começam imediatamente. A preferência `prefers-reduced-motion: reduce` desativa todas as transições da área principal; ida e volta são diretas.

No desktop o mascote fixo tem 100 px de largura; no mobile tem 76 px e fica abaixo do cabeçalho do menu. As mensagens começam abaixo da etiqueta. A máscara superior esmaece as mensagens durante a rolagem; campo e lateral permanecem fora dela.

Verificação desta animação: `npm test` (8 testes), typecheck, lint e build passaram. No navegador, preservação do mesmo nó do mascote e formulário, dissolução das 13 peças (três cartões, três linhas, sete estações), ida de 820 ms, volta de 360 ms, restauração do início e movimento reduzido sem animações ativas. Na medição local o pedido saiu aproximadamente 1 ms depois do envio; mensagem e andamento já estavam presentes no primeiro ciclo de renderização observado. Isso é uma medição local, não uma garantia de latência de rede.

Quadros em `design/png/`: `anim-0-inicio.png`, `anim-1-meio.png`, `anim-2-chat.png` (1440×900) e `anim-chat-390x844.png`. O meio foi capturado com as transições posicionadas em 400 ms. Só para essa captura, a resposta já recebida da API simulada foi segurada no navegador de QA, mantendo visíveis a pergunta e o andamento; o app não contém esse atraso. O quadro final usa a resposta normal da API. Na conferência mobile, o mascote começou em y=84 px, a etiqueta terminou em aproximadamente y=183 px e o primeiro balão começou em y=242 px, sem cobrir o menu ou as mensagens.

Os servidores de desenvolvimento e API já existentes foram preservados. Scripts e perfil temporários de QA ficaram fora de `public/` e foram removidos. Nenhum arquivo da referência pessoal foi copiado para o projeto; só a posição do personagem serviu como orientação.

## Conversa enxuta

`Conversa` usa `apresentar(mensagem)` para o balão. Resposta com rota mostra a frase curta; perguntas, esclarecimentos, erros e respostas sem rota mantêm o texto integral, conforme a regra existente. A `explicacao` vai para a nova prop opcional de `CartaoTrajeto` e é renderizada por `TextoResposta` dentro de um único `details/summary` “Ver detalhes”, sem `open`.

O cartão prioriza origem/destino, tempo total em minutos inteiros, baldeações e tarifa. Cada etapa foi reduzida a três linhas de orientação: embarque → desembarque, modal/linha, sentido e número de paradas. `caminhadaApos(trajeto, indice)` aparece no próprio passo, antes da próxima etapa. A seção Baldeações só lista trocas que ainda não foram representadas ali; se todas já aparecem no passo a passo, a seção é omitida. A comparação de nomes para evitar duplicação ignora diferenças de caixa e acentuação, sem criar aliases.

“Ver detalhes” reúne explicação completa, aviso, observações da tarifa, fontes do tempo e das trocas, link da tarifa e data de verificação. A mensagem “Tarifa não confirmada” permanece no resumo, fora do conteúdo recolhido.

A rolagem automática agora alinha o começo da última mensagem ou do cartão parcial com o início seguro de leitura, usando o padding real da área: 190 px no desktop e 146 px no celular, abaixo da máscara do mascote. Não rola a página inteira, não leva ao fim da resposta e não reposiciona a leitura a cada atualização de andamento. A última resposta reserva altura de leitura suficiente para permitir esse alinhamento mesmo com conteúdo curto. Abrir detalhes não dispara rolagem automática.

A máscara inferior foi retirada; a superior e a animação do mascote permanecem. Resumo em três colunas, espaçamentos menores e etapas compactas foram preparados para deixar resumo e início das etapas à vista em 390×844. A confirmação visual desta etapa está pendente, por orientação do dono devido à pouca memória. Os PNGs anteriores não representam a nova apresentação compacta.

Verificação desta etapa limitada a `npm test`, `npm run typecheck` e `npm run lint`, executados em sequência. Nenhum navegador, servidor ou build deve ser iniciado nesta conferência. Sem pacotes novos e sem alterações em regras, hook, serviços, API, tipos ou testes.
