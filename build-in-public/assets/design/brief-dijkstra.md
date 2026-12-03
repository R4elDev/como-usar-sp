# Pedido: imagem "Dijkstra, passo a passo"

O dono vai usar esta imagem em uma postagem. A publicação é dele; não publicar nada.

## Saída

- `estudo/dijkstra-passo-a-passo.png`, 1080 x 1350, mais prévia em 360 px.
- Identidade visual da série (posts 04 e 05): papel creme, grafite, vermelho, logo fundido ao papel.
- Português com acentos corretos. Legível no celular.

## Título

Como o caminho é escolhido

Apoio: Algoritmo de Dijkstra, passo a passo

## Texto explicativo (precisa estar na própria imagem)

O que é: uma receita para achar o caminho de menor custo em um mapa de pontos e ligações.
A regra: resolva sempre o ponto mais barato que falta e veja se, passando por ele, algum vizinho fica mais barato.

Cada passo abaixo leva sua frase explicativa junto do mapa. A imagem deve ser entendida sozinha, sem a legenda do post. Se não couber legível em 360 px, propor carrossel de duas imagens 1080 x 1350.

## Mapa de exemplo (didático, NÃO é a rede real; escrever "exemplo ilustrativo" na imagem)

Setas com direção e custo: A→B 2; A→C 5; B→C 1; B→D 7; C→D 2. Origem A, destino D.

## Quatro passos, cada um com o mapa e o ponto resolvido destacado

1. Começo em A (custo 0). Vejo os vizinhos: B = 2, C = 5. D ainda desconhecido.
2. Resolvo B, o mais barato (2). Por B: C cai de 5 para 3; D = 9.
3. Resolvo C (3). Por C: D cai de 9 para 5.
4. Chego em D (5). Melhor caminho: A → B → C → D.

## Fecho

Mais paradas, menos custo. No Como Usar SP, o custo é o tempo estimado, em segundos.

## Cuidados

- Não escrever que nós criamos o algoritmo: usamos o que vem na biblioteca NetworkX.
- Os custos do exemplo são números sem unidade; não apresentar como minutos reais.
- Não sugerir que já há IA, chat ou tela.
