---
name: publicar-blog
description: Procedimento para publicar ou atualizar o blog (repositório separado como-usar-sp-blog) no Netlify, com verificação como visitante anônimo. Use quando o dono pedir para subir, atualizar ou republicar o blog.
---

# Publicar o blog no Netlify

O blog vive em `C:\dev\como-usar-sp-blog` (repositório separado e independente) e é publicado em **https://como-usar-sp-blog.netlify.app** (site `como-usar-sp-blog`, id `d8ae0eb1-70b3-49c7-9cc3-2b05e8ff238b`). O método é **envio direto da pasta `out`** pelo MCP do Netlify. Não há deploy automático por Git: cada atualização exige um novo envio, que só acontece **a pedido do dono**.

## Antes de enviar

1. **Conteúdo novo?** `npm run sync` no blog (ele lê `C:\dev\como-usar-sp`). Confirme que o sync **não** sobrescreveu `public/logo.png` (deve ter menos de 100 KB).
2. **Imagens novas?** Rode `node scripts/mobile-images.mjs` (leia o script antes de aprovar: apaga só variantes órfãs dentro de `public/responsive`). Sem isso as imagens caem no PNG de 1,7 MB.
3. **Build de produção:** `CONTEXT=production npm run build`. O sensor `check-publish` **falha** se houver `[CONFIRMAR]` em `content/`. Não contorne.
4. **Verificações:** `node scripts/check.mjs` e, com o preview ligado (`npm run preview`, porta 4173), `node scripts/mobile-checks.mjs`.
5. **Varredura de dados pessoais** em `out/` e nos arquivos versionados (usuário local, e-mail, caminhos, token). Termos como `127.0.0.1` no texto das ADRs são legítimos.
6. `.netlify` precisa estar no `.gitignore` do blog.
7. Commit local no blog. **Push do GitHub é decisão separada do dono.**

## Enviar

Com as ferramentas `mcp__netlify__*` (carregue com ToolSearch):

1. `deploy-site` com `deployDirectory = C:\dev\como-usar-sp-blog\out` e `siteId` acima. **Nunca** crie site novo sem o dono confirmar; **nunca** toque nos outros sites da conta (`troca-de-turno-dev-spare`, `500recetasairfrayer`).
2. `get-deploy-for-site` até o estado ficar `ready`. O contexto deve ser `production`.
3. **Não** copie para lugar nenhum o `skew_protection_token` nem outros tokens que a resposta traga.

## Verificar como visitante anônimo (obrigatório)

```bash
for p in "/" "/dia/01/" "/artigo/01-dia-1-problema-e-escolhas/" "/adr/adr-011/" "/logo.png"; do
  curl -s -o /dev/null -L -w "%{http_code} $p\n" "https://como-usar-sp-blog.netlify.app$p"; done
```

Esperado: tudo `200`, e uma rota inventada devolve `404` com a página própria. Confira também que `CONFIRMAR` não aparece no artigo ao vivo.

## Lições registradas (30/11/2026)

- **Site novo vem com login de equipe para tudo (HTTP 401 para visitantes).** Corrigido com `update-visitor-access-controls`, `appliesTo: non-production-projects` e `requireSSOTeamLogin: true`: produção pública, versões de teste privadas. Confira o 401 sempre que criar um site.
- **O sync sobrescreveu o logo otimizado** (2,87 MB em todas as páginas). O sync agora preserva o logo, e `check.mjs` e `mobile-checks.mjs` reprovam imagem compartilhada acima de 100 KB.
- **O Netlify injeta 1 `<script>`** (`/.netlify/scripts/hud?variant=public`) em cada página servida. Os arquivos enviados têm zero scripts; esse é o único JavaScript visível ao vivo e não vem do nosso código. Não afirme "zero JavaScript" sobre o site ao vivo sem esta ressalva.
- Deploy manual sem Git: o dono pode conectar o GitHub no painel do Netlify depois (um clique dele) para publicar por push; nesse caso o sensor `CONTEXT=production` barra rascunho no build da Netlify.

## Não fazer

- Não faça deploy sem pedido do dono. Não publique com `[CONFIRMAR]`.
- Não restaure nem "volte" deploy antigo: corrija à frente e reenvie.
- Não mude o acesso de outros sites nem crie variáveis de ambiente com segredos.
