# Publicar e atualizar o app (gratuito)

O app roda no **Cloudflare Workers** (site e servidor) com o banco **Cloudflare D1**. Os dois têm plano gratuito,
não "dormem" e não pedem cartão de crédito. Tudo é feito pelo navegador, em uns 10 minutos.

## 1. Criar a conta
Crie uma conta gratuita em **https://dash.cloudflare.com/sign-up** (e-mail e senha) e confirme o e-mail.

## 2. Criar o banco de dados
1. No painel: **Storage & Databases › D1 SQL Database › Create**.
2. Nome: `desgaste-ativos` → **Create**. (As tabelas são criadas sozinhas no primeiro acesso.)

## 3. Criar o app
1. **Compute (Workers) › Workers & Pages › Create › Start with Hello World** (ou "Create Worker").
2. Nome: `desgaste-ativos` → **Deploy**.
3. Clique em **Edit code**. Apague todo o conteúdo de `worker.js` e cole o conteúdo do arquivo
   [`publicar/worker-completo.js`](../publicar/worker-completo.js) (no GitHub: abra o arquivo › botão *Copy raw file*).
4. **Deploy**.

## 4. Ligar o banco ao app
1. Volte ao Worker › **Bindings** (ou *Settings › Bindings*) › **Add binding › D1 database**.
2. **Variable name:** `DB` (exatamente assim) · **D1 database:** `desgaste-ativos` → **Add binding / Deploy**.

## 5. (Opcional) Código de acesso
Para que só a equipe use o app: Worker › **Settings › Variables and Secrets › Add** → tipo *Secret*,
nome `CODIGO_ACESSO`, valor = o código (ex.: `manut2027`). Cada aparelho pede o código uma vez.

## 6. Pronto
O link aparece no topo do Worker: `https://desgaste-ativos.SEU-SUBDOMINIO.workers.dev`.
Mande o link para a equipe. No celular, dá para **Adicionar à tela inicial** (Chrome: menu ⋮; iPhone: Compartilhar)
e ele vira um ícone, como um aplicativo.

---

## Atualizar depois de uma alteração no código
1. Edite `app/index.html` (tela) ou `app/worker.js` (servidor).
2. Rode `node scripts/montar.mjs` para gerar `publicar/worker-completo.js`.
3. Cole o novo `worker-completo.js` no editor do Worker (passo 3) e clique **Deploy**. Os dados não são afetados.

Alternativa pelo terminal: coloque o ID do banco em `wrangler.toml` e rode `npx wrangler deploy`.

## Backup dos dados
- O D1 guarda automaticamente as versões dos últimos 7 dias (*Time Travel*), dá para voltar no tempo pelo painel.
- No app: **Baixar planilha (Excel)**, no rodapé da tela, baixa todas as peças e medidas.

## Limites do plano gratuito (sobram para uma unidade)
100 mil acessos por dia, 5 milhões de linhas lidas e 100 mil gravadas por dia, 500 MB de banco.
