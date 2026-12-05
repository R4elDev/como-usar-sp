# Tela Como Usar SP

`TelaConversa` é a fronteira cliente. Consome `useConversa`, guarda apenas o rascunho visual e coordena foco, nova conversa e repetição. Não há chamada de rede em componentes. A página e o layout continuam componentes de servidor; Poppins e Pangolin são carregadas com `next/font/google` e servidas pelo app.

- `Lateral`, `NovaConversa`, `Recentes`: navegação e exemplos reais guardados pelo hook; menu mobile nativo recolhido. `titulo` e `perguntaDe` vêm da camada de regras.
- `BoasVindas`, `Mascote`, `CartaoAcao`: composição inicial do modelo final. Os cartões ativos preenchem e focam o campo; estações próximas e caminhos salvos estão identificados como em breve.
- `LinhasDecorativas`: três paths e sete círculos, com os IDs do protótipo. Uma única escala mantém as estações redondas; a folga horizontal vira espaço e extensão dos segmentos até as bordas.
- `CampoMensagem`: controle HTML real, limite compartilhado `LIMITE_DA_MENSAGEM`, Enter envia, Shift+Enter permite outra linha e composição de texto é respeitada. Borda de 2 px, sombra, foco explícito, texto de 20 px e botão com estados distintos.
- `Conversa`, `CartaoTrajeto`, `TextoResposta`: apresentação provisória, sem animação. Renderizam texto, andamento com `aria-live`, rota parcial e final, etapas, baldeações, tarifa, observações e fontes recebidas. Tarifa nula omite valores, inclusive mínimo. Apenas links HTTP(S) são aceitos; negrito e quebras são tratados com elementos React e texto escapado.

As três artes estão em `public/marca/`, copiadas sem alteração do protótipo. O app não usa paths para texto nem inclui os exemplos estáticos de Recentes. As cores das linhas da tela inicial são decorativas.

## Verificação desta entrega

`npm test` (8 testes), `npm run typecheck`, `npm run lint` e `npm run build` passaram. Sem pacotes novos ou mudanças em configurações, hook, regras, serviços, tipos, proxy ou testes.

Conferência no navegador em 1440×900, 1444×1066, 1366×768, 1920×1080 e 390×844: sem barra horizontal, estações redondas, IDs preservados, zero animações, fontes reais e atalhos dos cartões funcionando. Contraste medido no campo: placeholder **7,08:1**, texto **16,24:1**, contra fundo branco. Títulos e subtítulos dos três cartões têm o mesmo tamanho em cada resolução.

Com a API simulada já disponível na porta 8000, foi enviada a pergunta `de Vila Madalena para Sé`. Conferidos: resposta final, cartão de duas etapas, fonte e data da tarifa, persistência em Recentes, nova conversa e repetição. A simulação terminou rápido demais para observar os estados intermediários entre capturas; a renderização do cartão parcial foi verificada separadamente. Também foram conferidos negrito seguro, escape de HTML, tarifa não confirmada e bloqueio de URL com protocolo inseguro, sem introduzir dados de teste no app.

Capturas em `design/png/`: `next-1440x900.png`, `next-390x844.png` e `next-conversa-1440x900.png`. A captura de conversa mostra o início da conversa; o cartão completo e suas fontes são acessíveis pela rolagem normal da área de mensagens.

Chat e animações aguardam a especificação final do dono. O backend não foi iniciado por esta entrega. O servidor frontend usado na conferência e os arquivos temporários de QA são encerrados/removidos ao concluir.
