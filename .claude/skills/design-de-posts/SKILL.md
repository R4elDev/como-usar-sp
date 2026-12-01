---
name: design-de-posts
description: Procedimento para projetar a imagem de um post do Build in Public (LinkedIn e blog): comunicação clara e limpa, com a vida do projeto, que é o traço desenhado à mão. Use ao criar, refazer ou revisar qualquer imagem de post, capa, diagrama de conexões ou print do Maestri.
---

# Design de posts

Objetivo: a imagem **comunica a ideia do post em 3 segundos** e tem a cara do projeto: papel, giz, lápis, traço de mão, como no logo (`build-in-public/assets/logo.png`). **Limpo e comunicativo** vem primeiro; o desenho à mão serve à mensagem, não decora.

## Restrição de formato (importante)

- O MCP de LinkedIn escolhido publica **uma imagem por post**. O entregável principal de cada post é **uma imagem-herói** que funciona sozinha.
- Imagens extras (diagrama, print, detalhe) são para o **blog** e para quem quiser colar manualmente.
- Formato da imagem-herói: **1080 x 1350** (vertical 4:5, ocupa mais a tela do celular). Gere também 1200 x 1200 só se o usuário pedir.

## Princípios

1. **Uma ideia por imagem.** Escreva a ideia em uma frase antes de desenhar. Se precisar de "e", são duas imagens.
2. **Três níveis de leitura:** título (a ideia), elemento visual central (diagrama, print ou desenho), apoio (legenda ou rótulo). Nada além disso.
3. **Pouco texto.** Título até 8 palavras, apoio até 12. O texto do post carrega o resto.
4. **Espaço em branco.** Pelo menos 35% da imagem vazia. Se está apertado, corte.
5. **Hierarquia por tamanho e cor**, não por enfeite. Vermelho `#CC0000` só no que importa (palavra-chave, seta principal, número-chave). Preto `#202024` para o resto. Amarelo `#FFD700` e azul `#263C89` com moderação, como no logo.
6. **O traço tem função:** seta guia a leitura, círculo destaca, linha liga duas coisas, sublinhado marca o título. Rabisco sem função sai.
7. **Mostrar relação, não listar.** Se o post fala de coisas que se conectam (agentes, fontes de dados, decisões), desenhe nós e ligações. Ver "Informações se ligando".
8. **Identidade de série:** tag manuscrita "Dia N" no canto, o logo pequeno, uma assinatura de sublinhado vermelho. O mesmo posicionamento em todos os posts.

## Legibilidade (checagem obrigatória)

- Texto de corpo com pelo menos **40 px** na imagem de 1080 px. Título com pelo menos 90 px.
- Contraste do texto com o papel de pelo menos **4,5:1**.
- Teste: reduza a imagem para 360 px de largura. O título e a ideia continuam legíveis? Se não, aumente ou corte.
- Fonte manuscrita só onde a leitura aguenta. Texto longo de documento vai em fonte manuscrita legível (Kalam, Schoolbell, Gloria Hallelujah), não em fonte decorativa pesada.
- Nenhum texto cortado, sobreposto ou apoiado em textura que atrapalhe.

## Aparência à mão (técnicas)

- **Fontes** manuscritas livres (OFL) guardadas em `build-in-public/assets/fonts/`, com a licença junto.
- **Textura de giz e lápis** por filtro SVG: `feTurbulence` de alta frequência como máscara de falhas de cera, mais `feDisplacementMap` leve para a borda tremer.
- **Letras irregulares** com seed fixa (resultado reproduzível): rotação de -2 a +2 graus, deslocamento vertical de -2 a +2 px, escala 0,96 a 1,04.
- **Molduras, setas, círculos e linhas** feitos como traços de mão, com duas ou três passadas levemente deslocadas e espessura variável. Bibliotecas permitidas: `rough.js` e `perfect-freehand` (MIT), copiadas para `assets/design/vendor/` com a licença, versões fixas. Mais nada sem pedir.
- **Papel** creme `#F5EDE2` com textura leve e cantos um pouco escurecidos.
- **Sem cara de interface:** nada de cantos arredondados perfeitos, cabeçalho escuro de tabela, sombra de cartão, ícone vetorial limpo demais.

## Tipografia a lápis (regra do dono: letra que pareça feita a lápis de verdade)

Fonte digital com filtro lê como "letra de computador". O alvo é **lettering desenhado**: traço de grafite, de lápis de cor e de giz, com pressão variável e imperfeição.

**Hierarquia de lettering (mais títulos, todos desenhados):**
1. **Título principal**, grande, em giz vermelho ou grafite escuro.
2. **Subtítulo** ou frase de apoio, menor, em grafite.
3. **Rótulos de seção** e **números-chave** em letra grande desenhada (como os "1.351 / 7 / 9").
4. **Anotações de margem:** palavra curta com seta, como quem comenta o próprio caderno.
5. **Tag do dia** ("Dia N") no canto, sempre no mesmo lugar.

Mais títulos não significa mais texto: continue com poucas palavras, só distribuídas em mais níveis.

**Como renderizar (em ordem de preferência, avalie lado a lado antes de escolher):**
- **Lettering por traço (preferido para títulos):** letra montada a partir de uma fonte de **traço único** (dados Hershey, domínio público, guardados em `assets/design/vendor/` com o aviso de licença) desenhada com `perfect-freehand`: espessura variável (mais pressão no começo e no fim), tremor leve, passadas duplas, ponta que passa um pouco do ponto. Dá a cara de lápis de verdade e **mantém a ordem dos traços**, o que permite animar a escrita no blog.
- **Fontes de lápis OFL** para o corpo e para o que precisa ler bem: testar Reenie Beanie, Over the Rainbow, Covered By Your Grace, Just Another Hand, Nanum Pen Script, Waiting for the Sunrise, Shadows Into Light, Gaegu, Sue Ellen Francisco, Zeyada, Homemade Apple, Annie Use Your Telescope. Descartar as que parecem marcador digital.
- **Textura de grafite:** grão por `feTurbulence` multiplicado sobre o traço, mais claro onde o "papel" tem relevo, halo suave de grafite, uma ou outra mancha. Grafite `#202024` entre 70% e 90% de opacidade. Vermelho `#CC0000` com cara de lápis de cor ou giz (grão de cera), não chapado.
- Entregue o motor de lettering como módulo reutilizável (`assets/design/lettering.mjs`: texto entra, caminhos SVG com ordem dos traços saem) para o blog reaproveitar na animação.

**Legibilidade manda:** texto que não lê a 360 px de largura volta para uma fonte de lápis mais clara. Lettering por traço é para títulos e números, e texto corrido usa fonte de lápis legível.

## Informações se ligando (diagramas)

- Desenhe **nós** (formas e desenhos pequenos) e **ligações** (cordas, setas) como no canvas do Maestri: agentes ligados ao coordenador, fontes de dados que alimentam o grafo, ADR que substitui ADR.
- O conteúdo do diagrama vem dos documentos do repositório (`docs/arquitetura.md`, `docs/decisoes.md`, `CLAUDE.md`). **Não invente** nó ou ligação que não exista.
- Diga o que cada ligação significa com uma palavra escrita à mão ("pesquisa", "valida", "relata").
- No máximo 7 nós por diagrama.

## Prints do Maestri

- Use as capturas que o usuário colocar em `build-in-public/assets/maestri/`. **Não capture a tela por conta própria.**
- Antes de usar: confira e **recorte ou cubra** terminal com caminhos pessoais, e-mails, nomes de usuário, tokens, janelas de outros programas. Se não der para tirar, não use.
- Enquadre o print como foto colada no papel (fita adesiva desenhada) e anote com giz: setas e rótulos manuscritos apontando o que importa.

## Passos

1. Leia o `post.md` e escreva a ideia em uma frase.
2. Escolha o elemento central: diagrama de conexões, print real, ou desenho. Justifique em uma linha.
3. Faça um **esboço de composição** (blocos e hierarquia) antes de estilizar.
4. Gere a imagem-herói em HTML, CSS e SVG, renderizada no Chrome headless. Guarde o fonte em `build-in-public/assets/design/`.
5. Rode a checagem de legibilidade.
6. **Abra o PNG** e confira corte, contraste, texto e a regra dos 40% de espaço vazio.
7. Entregue primeiro **uma imagem em duas direções** para o usuário escolher; só depois aplique ao resto da série.
8. Atualize `prints/LEIAME.txt` do post: o que a imagem mostra e de onde vem cada informação.

## Não fazer

- Não altere o texto do post nem o texto citado de documentos.
- Não inclua terminal, barra de endereço, caminhos pessoais, e-mails, chaves, tokens, portal autenticado da SPTrans nem dados do feed bruto.
- Não use mais de 4 cores além do papel.
- Não rode git nem publique.
