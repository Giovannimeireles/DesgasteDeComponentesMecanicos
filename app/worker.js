/**
 * Desgaste de Ativos — servidor (Cloudflare Workers + banco D1).
 *
 * - Entrega a página do app (index.html) em qualquer endereço que não seja /api/.
 * - API simples em JSON:
 *     GET  /api/dados                         → {ativos, medicoes}
 *     POST /api/salvar   {aba, obj}           → cria/atualiza e devolve tudo
 *     POST /api/excluir  {aba, id}            → exclui e devolve tudo
 *   aba = "Ativos" ou "Medicoes". Cada registro é guardado como JSON (fácil de evoluir).
 * - Código de acesso opcional: crie a variável CODIGO_ACESSO no painel do Cloudflare.
 *
 * As tabelas são criadas automaticamente na primeira chamada.
 */
import HTML from './index.html';

const TABELAS = { Ativos: 'ativos', Medicoes: 'medicoes' };
let pronto = false;

async function preparar(db) {
  if (pronto) return;
  await db.batch([
    db.prepare('CREATE TABLE IF NOT EXISTS ativos (id TEXT PRIMARY KEY, dados TEXT NOT NULL, atualizado TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS medicoes (id TEXT PRIMARY KEY, ativo_id TEXT NOT NULL, dados TEXT NOT NULL, atualizado TEXT)'),
    db.prepare('CREATE INDEX IF NOT EXISTS medicoes_ativo ON medicoes (ativo_id)'),
  ]);
  pronto = true;
}

async function tudo(db) {
  const [a, m] = await db.batch([db.prepare('SELECT dados FROM ativos'), db.prepare('SELECT dados FROM medicoes')]);
  return {
    ativos: a.results.map((r) => JSON.parse(r.dados)),
    medicoes: m.results.map((r) => JSON.parse(r.dados)),
  };
}

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (!url.pathname.startsWith('/api/')) {
      return new Response(HTML, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' } });
    }
    if (env.CODIGO_ACESSO && req.headers.get('x-codigo') !== String(env.CODIGO_ACESSO)) return json({ erro: 'codigo' }, 401);
    if (!env.DB) return json({ erro: 'Banco de dados não ligado ao app (vínculo D1 com o nome DB).' }, 500);

    try {
      await preparar(env.DB);
      if (url.pathname === '/api/dados' && req.method === 'GET') return json(await tudo(env.DB));
      if (req.method !== 'POST') return json({ erro: 'Método não permitido' }, 405);

      const corpo = await req.json();
      const tabela = TABELAS[corpo.aba];
      if (!tabela) return json({ erro: 'Aba inválida' }, 400);
      const agora = new Date().toISOString();

      if (url.pathname === '/api/salvar') {
        const o = corpo.obj;
        if (!o || typeof o.id !== 'string' || !o.id || o.id.length > 64) return json({ erro: 'Registro sem id' }, 400);
        const dados = JSON.stringify(o);
        if (dados.length > 50000) return json({ erro: 'Registro grande demais' }, 400);
        if (tabela === 'ativos') {
          await env.DB.prepare('INSERT INTO ativos (id, dados, atualizado) VALUES (?1, ?2, ?3) ON CONFLICT(id) DO UPDATE SET dados = ?2, atualizado = ?3')
            .bind(o.id, dados, agora).run();
        } else {
          await env.DB.prepare('INSERT INTO medicoes (id, ativo_id, dados, atualizado) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(id) DO UPDATE SET ativo_id = ?2, dados = ?3, atualizado = ?4')
            .bind(o.id, String(o.ativo_id || ''), dados, agora).run();
        }
      } else if (url.pathname === '/api/excluir') {
        const id = String(corpo.id || '');
        if (tabela === 'ativos') {
          await env.DB.batch([
            env.DB.prepare('DELETE FROM medicoes WHERE ativo_id = ?1').bind(id),
            env.DB.prepare('DELETE FROM ativos WHERE id = ?1').bind(id),
          ]);
        } else {
          await env.DB.prepare('DELETE FROM medicoes WHERE id = ?1').bind(id).run();
        }
      } else {
        return json({ erro: 'Endereço desconhecido' }, 404);
      }
      return json(await tudo(env.DB));
    } catch (e) {
      return json({ erro: String((e && e.message) || e) }, 500);
    }
  },
};
