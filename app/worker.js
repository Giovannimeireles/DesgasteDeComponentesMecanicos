/**
 * Desgaste de Peças: servidor (Cloudflare Workers + banco D1).
 *
 * - Entrega a página do app (index.html) em qualquer endereço que não seja /api/.
 * - API simples em JSON:
 *     GET  /api/saude                         → {ok, app, banco}: diz se o app E o banco estão no ar
 *     GET  /api/dados                         → {ativos, medicoes}
 *     POST /api/salvar   {aba, obj}           → confere, cria ou atualiza
 *     POST /api/excluir  {aba, id}            → manda para a lixeira (nada é apagado de verdade)
 *   aba = "Ativos" ou "Medicoes". Cada registro é guardado como JSON (fácil de evoluir).
 *   salvar e excluir devolvem todos os dados; com {curta: true} devolvem só {ok: true} (gasta menos do banco).
 * - Lixeira: o registro excluído ganha a data em "excluido_em" e some das listas. Salvar de novo sem essa marca o traz de volta.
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

/** Tudo o que não está na lixeira. Peça excluída esconde também as medidas dela. */
async function tudo(db) {
  const [a, m] = await db.batch([db.prepare('SELECT dados FROM ativos'), db.prepare('SELECT dados FROM medicoes')]);
  const ler = (r) => { try { const o = JSON.parse(r.dados); return o && !o.excluido_em ? [o] : []; } catch { return []; } };
  const ativos = a.results.flatMap(ler), vivos = new Set(ativos.map((x) => x.id));
  return { ativos, medicoes: m.results.flatMap(ler).filter((x) => vivos.has(x.ativo_id)) };
}

/* ---------------------------------------------------------------- conferência dos dados
   Um registro errado atrapalharia todos os celulares, então ele é recusado aqui. */
const ID = /^[\w-]{1,64}$/;
const vazio = (v) => v === undefined || v === null || v === '';
const numero = (v) => typeof v === 'number' && Number.isFinite(v) && Math.abs(v) <= 1e9;
const numeroOuVazio = (v) => vazio(v) || numero(v);
const texto = (max) => (v) => vazio(v) || ((typeof v === 'string' || typeof v === 'number') && String(v).length <= max);
const simOuVazio = (v) => vazio(v) || v === 'SIM' || typeof v === 'boolean';
const lista = (...l) => (v) => l.includes(v);
/** Data real, no formato AAAA-MM-DD, entre 1990 e amanhã (o fuso do celular pode estar um dia à frente). */
function dataValida(v) {
  if (typeof v !== 'string' || !/^\d{4}-\d\d-\d\d$/.test(v)) return false;
  const d = new Date(v + 'T00:00:00Z');
  return !isNaN(d) && d.toISOString().slice(0, 10) === v && v >= '1990-01-01' && d.getTime() <= Date.now() + 864e5;
}
/** Campos aceitos em cada tabela. O que não está aqui não é gravado. */
const CAMPOS = {
  ativos: {
    id: (v) => typeof v === 'string' && ID.test(v),
    nome: (v) => typeof v === 'string' && v.trim().length >= 1 && v.length <= 80,
    tipo: lista('espessura', 'diametro', 'corrente', 'folga', 'outro'),
    base: (v) => vazio(v) || v === 'dias' || v === 'horas',
    nominal: numero, limite: numero, unidade: texto(12), tag: texto(80),
    passo: numeroOuVazio, n_passos: numeroOuVazio, h_dia: (v) => vazio(v) || (numero(v) && v > 0 && v <= 24),
    antecedencia: numeroOuVazio, alerta_pct: numeroOuVazio, obs: texto(500), criado_em: texto(40), excluido_em: texto(40),
  },
  medicoes: {
    id: (v) => typeof v === 'string' && ID.test(v),
    ativo_id: (v) => typeof v === 'string' && ID.test(v),
    data: dataValida, valor: numero,
    horimetro: numeroOuVazio, leitura_hor: numeroOuVazio, hor_estimado: simOuVazio, intervencao: simOuVazio,
    leituras: texto(500), responsavel: texto(80), obs: texto(500), criado_em: texto(40), excluido_em: texto(40),
  },
};
/** Devolve só os campos conhecidos, ou {erro} dizendo qual está errado. */
function conferir(tabela, o) {
  if (!o || typeof o !== 'object' || Array.isArray(o)) return { erro: 'Registro vazio.' };
  const limpo = {};
  for (const [campo, serve] of Object.entries(CAMPOS[tabela])) {
    if (!serve(o[campo])) return { erro: `Confira o campo "${campo}".` };
    if (o[campo] !== undefined) limpo[campo] = o[campo];
  }
  if (tabela === 'ativos' && limpo.nominal === limpo.limite) return { erro: 'O limite precisa ser diferente da medida nova.' };
  return { limpo };
}

/* ---------------------------------------------------------------- respostas */
const SEGURANCA = {
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'no-referrer',
  'x-frame-options': 'DENY',
  'x-robots-tag': 'noindex',
  'strict-transport-security': 'max-age=31536000',
  'permissions-policy': 'camera=(), microphone=(), geolocation=()',
  // a página usa script e estilo embutidos; nada é carregado de outro site nem enviado para outro site
  'content-security-policy': "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
};
const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...SEGURANCA },
  });
/** Plano grátis do D1: ao passar do limite diário, as consultas falham até a virada do dia em UTC (21h de Brasília). */
function respostaErro(e) {
  const msg = String((e && e.message) || e);
  if (/free tier|daily .*limit/i.test(msg)) return json({ erro: 'limite' }, 503);
  console.error(msg);
  return json({ erro: 'Erro no banco de dados. Tente de novo em alguns minutos.' }, 500);
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (!url.pathname.startsWith('/api/')) {
      return new Response(HTML, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache', ...SEGURANCA } });
    }
    if (url.pathname === '/api/saude') {
      try {
        if (!env.DB) throw new Error('sem vínculo com o banco');
        await env.DB.prepare('SELECT 1').first();
        return json({ ok: true, app: true, banco: true });
      } catch (e) {
        const limite = /free tier|daily .*limit/i.test(String((e && e.message) || e));
        return json({ ok: false, app: true, banco: false, erro: limite ? 'limite' : 'banco' }, 503);
      }
    }
    if (env.CODIGO_ACESSO && req.headers.get('x-codigo') !== String(env.CODIGO_ACESSO)) return json({ erro: 'codigo' }, 401);
    if (!env.DB) return json({ erro: 'Banco de dados não ligado ao app (vínculo D1 com o nome DB).' }, 500);

    try {
      if (url.pathname === '/api/dados' && req.method === 'GET') {
        await preparar(env.DB);
        return json(await tudo(env.DB));
      }
      if (req.method !== 'POST') return json({ erro: 'Método não permitido' }, 405);
      // só aceita gravação vinda da própria página do app (outro site não consegue gravar pelo navegador)
      if (!/^application\/json/i.test(req.headers.get('content-type') || '')) return json({ erro: 'Envie os dados em JSON.' }, 415);
      const origem = req.headers.get('origin');
      if (origem && origem !== url.origin) return json({ erro: 'Origem não permitida' }, 403);

      const bruto = await req.text();
      if (bruto.length > 20000) return json({ erro: 'Registro grande demais' }, 400);
      let corpo;
      try { corpo = JSON.parse(bruto); } catch { return json({ erro: 'JSON inválido' }, 400); }
      const tabela = corpo && Object.hasOwn(TABELAS, corpo.aba) ? TABELAS[corpo.aba] : null;
      if (!tabela) return json({ erro: 'Aba inválida' }, 400);
      const agora = new Date().toISOString();

      if (url.pathname === '/api/salvar') {
        const { limpo: o, erro } = conferir(tabela, corpo.obj);
        if (erro) return json({ erro }, 400);
        await preparar(env.DB);
        const dados = JSON.stringify(o);
        if (tabela === 'ativos') {
          await env.DB.prepare('INSERT INTO ativos (id, dados, atualizado) VALUES (?1, ?2, ?3) ON CONFLICT(id) DO UPDATE SET dados = ?2, atualizado = ?3')
            .bind(o.id, dados, agora).run();
        } else {
          const peca = await env.DB.prepare('SELECT dados FROM ativos WHERE id = ?1').bind(o.ativo_id).first();
          if (!peca || JSON.parse(peca.dados).excluido_em) return json({ erro: 'Esta peça não existe mais. Outra pessoa pode ter excluído.' }, 400);
          await env.DB.prepare('INSERT INTO medicoes (id, ativo_id, dados, atualizado) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(id) DO UPDATE SET ativo_id = ?2, dados = ?3, atualizado = ?4')
            .bind(o.id, o.ativo_id, dados, agora).run();
        }
      } else if (url.pathname === '/api/excluir') {
        if (typeof corpo.id !== 'string' || !ID.test(corpo.id)) return json({ erro: 'Registro sem id' }, 400);
        await preparar(env.DB);
        await env.DB.prepare(`UPDATE ${tabela} SET dados = json_set(dados, '$.excluido_em', ?2), atualizado = ?2 WHERE id = ?1`).bind(corpo.id, agora).run();
      } else {
        return json({ erro: 'Endereço desconhecido' }, 404);
      }
      return json(corpo.curta ? { ok: true } : await tudo(env.DB));
    } catch (e) {
      return respostaErro(e);
    }
  },
};
