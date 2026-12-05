---
name: usar-nextjs
description: Como trabalhar no frontend Next.js deste projeto, conferido na documentação que vem dentro do pacote instalado (App Router, Server e Client Components, Route Handler com streaming, fontes, variáveis de ambiente, Tailwind 4, testes). Use sempre que for criar, alterar, depurar, testar ou explicar qualquer coisa em frontend/, componente, página, hook, chat ou ligação com a API, mesmo que ninguém diga "Next".
---

# Usar o Next.js

Conferido em 05/12/2026 com `next 16.5.0`, `react 19.3.1`, `tailwindcss 4.3.3`, Node 26.

## Antes de escrever código

Esta versão do Next muda coisas que você "lembra". A documentação da versão exata está em
`frontend/node_modules/next/dist/docs/app/` (veja também `frontend/AGENTS.md`).

| Assunto | Arquivo |
|---|---|
| Estrutura de pastas | `getting-started/project-structure.md` |
| Server e Client Components | `getting-started/server-and-client-components.md` |
| Route Handlers | `getting-started/route-handlers.md`, `guides/backend-for-frontend.md` |
| Cache Components | `getting-started/caching.md` |
| Fontes e imagens | `getting-started/fonts.md`, `getting-started/images.md` |
| Variáveis de ambiente | `guides/environment-variables.md` |

## Mapa e donos

| Pasta | O que tem | Quem escreve |
|---|---|---|
| `src/app/` (páginas, layout, CSS) | telas | Codex (design) |
| `src/components/` | componentes visuais | Codex (design) |
| `public/` | imagens servidas | Codex (design) |
| `src/app/api/` | ponte com o backend | lógica |
| `src/features/conversa/` | regras puras, sem React | lógica |
| `src/hooks/` | `useConversa`, `useRecentes` | lógica |
| `src/services/` | fetch e leitura de SSE | lógica |
| `src/types/` | espelho de `backend/app/schemas` | lógica |
| `tests/` | Vitest | lógica |
| `design/` | referências e protótipos estáticos; fora do lint | Codex |

## O caminho de uma mensagem

`componente` → `useConversa.enviar` → `services/conversa.ts` → `POST /api/conversa/stream`
(no servidor do Next) → `POST {BACKEND_URL}/conversa/stream` → eventos `inicio`, `etapa`,
`trajeto`, `fim` ou `erro` → `features/conversa/estado.ts` → tela.

Componente **não** chama `fetch` nem lê SSE: usa o que `useConversa` entrega.

## Regras do framework

- Componente é **de servidor** por padrão. `"use client"` só na menor peça que precisa de estado,
  evento ou API do navegador; tudo que ela importa vai junto para o navegador.
- Props de servidor para cliente precisam ser serializáveis.
- `cacheComponents` está ligado (`next.config.ts`): nada de `export const dynamic`. Dado lido em
  tempo de pedido numa página fica dentro de `<Suspense>`.
- Handler `POST` não é cacheado. Para streaming, devolva o `body` da resposta de origem.
- `BACKEND_URL` é lida só no servidor (padrão `http://127.0.0.1:8000`). Nunca use `NEXT_PUBLIC_`
  para endereço interno ou segredo: esse prefixo vai para o navegador e é fixado no build.
- O proxy não repassa cabeçalhos do navegador e não devolve o erro cru do backend.
- Fontes com `next/font` (hospedadas pelo próprio app; o download acontece no build).
- `localStorage` só no cliente, com `useSyncExternalStore` (veja `useRecentes`), para o HTML do
  servidor e o do navegador não divergirem.

## Regras do projeto na tela

- `tarifa.valor_brl === null`: não mostre valor; mostre as observações.
- Tempo é estimativa. Nunca exiba status de operação, horário exato ou cor oficial de linha.
- Texto vindo da IA é texto: nada de `dangerouslySetInnerHTML`.
- Dado de demonstração não aparece no app de verdade.
- Acessibilidade: rótulo no campo, foco visível, contraste de texto de pelo menos 4,5:1,
  andamento anunciado com `aria-live`.

## Conferir antes de fechar

```bash
cd frontend
npm test && npm run typecheck && npm run lint && npm run build
npm run dev   # com a API em outra janela: cd backend && uv run uvicorn app.main:app
```
