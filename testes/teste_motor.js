// Testes automáticos da conta de previsão do app Desgaste de Peças. Uso: node testes/teste_motor.js
// Testes do motor de previsão. Rodar: node testes/teste_motor.js   (sem dependências)
// O motor é lido direto de app/index.html: o que é testado aqui é o mesmo código que roda no app.
const assert = require('assert');
const pagina = require('fs').readFileSync(require('path').join(__dirname, '..', 'app', 'index.html'), 'utf8');
const inicio = pagina.indexOf('/* ================================================================ MOTOR DE PREVISÃO');
const fim = pagina.indexOf('/* ================================================================ GRÁFICO');
assert.ok(inicio > 0 && fim > inicio, 'títulos MOTOR DE PREVISÃO e GRÁFICO não encontrados em app/index.html');
const {prever, situacao, horasPorDia, minimoCurva} = new Function(pagina.slice(inicio, fim) + '\nreturn {prever, situacao, horasPorDia, minimoCurva};')();
let feitos = 0;
const teste = (nome, f) => { try { f(); feitos++; console.log('ok   ' + nome); } catch (e) { console.log('ERRO ' + nome + '\n     ' + e.message); process.exitCode = 1; } };
const perto = (v, alvo, tol = 1) => assert.ok(v != null && Math.abs(v - alvo) <= tol, `esperado ~${alvo}, veio ${v}`);
const mm = (t, y, nova, limite, op = {}) => prever(t, y, nova, limite, {minimo: minimoCurva({nominal: nova, limite, unidade: 'mm'}), horizonte: 175200, ...op});
let semente = 999; const rnd = () => (semente = semente*16807 % 2147483647)/2147483647, ruido = a => (rnd() - .5)*2*a;

/* ---- caso de referência: 100, 99, 96, 91, 84, 75 mm a cada 100 h, troca em 50 mm (chega em ~707 h) */
const H = [0, 100, 200, 300, 400, 500], Y = [100, 99, 96, 91, 84, 75], ref = n => mm(H.slice(0, n), Y.slice(0, n), 100, 50);
teste('referência, 1 medida: sem previsão', () => { const p = ref(1); assert.equal(p.modelo, 'sem previsão'); assert.equal(p.previsto, null); assert.equal(situacao(p, null, null), 'medir'); });
teste('referência, 2 medidas: reta e previsão inicial', () => { const p = ref(2); assert.equal(p.modelo, 'reta'); perto(p.previsto, 4900); assert.ok(p.inicial); });
teste('referência, 3 medidas: já é curva (507 h; pior 338 h)', () => { const p = ref(3); assert.equal(p.modelo, 'acelerando'); perto(p.previsto, 507.1); perto(p.pior, 338.1); assert.ok(!p.inicial); });
teste('referência, 4 medidas: 407 h; pior 271 h', () => { const p = ref(4); assert.equal(p.modelo, 'acelerando'); perto(p.previsto, 407.1); perto(p.pior, 271.4); });
teste('referência, 6 medidas: 207 h; pior 166 h', () => { const p = ref(6); assert.equal(p.modelo, 'acelerando'); perto(p.previsto, 207.1); perto(p.pior, 165.7); });

/* ---- 3 medidas */
teste('3 retas com ruído de 0,05 mm: continua reta', () => {
  assert.equal(mm([0,100,200], [100.05,98.95,98.05], 100, 90).modelo, 'reta');
  assert.equal(mm([0,100,200], [99.95,99.05,97.95], 100, 90).modelo, 'reta');
});
teste('3 acelerando: curva, muito antes que a reta', () => { const p = mm([0,100,200], [100,99.5,98], 100, 90); assert.equal(p.modelo, 'acelerando'); perto(p.previsto, 247); perto(p.pior, 165); });
teste('3 desacelerando: pior caso não acredita na melhora', () => { const p = mm([0,100,200], [100,98,97.2], 100, 90); assert.equal(p.modelo, 'desacelerando'); assert.ok(p.previsto <= 2*520 && p.pior <= 520); });
teste('casos que um leigo chama de curva', () => {
  for (const [t, y, nova, lim] of [
    [[0,30,60], [30,29.8,29.4], 30, 24], [[0,30,60], [100,98,95], 100, 50], [[0,30,60], [100,98,95.5], 100, 50],
    [[0,100,200], [100,99.6,98.4], 100, 50], [[0,100,200], [100,99.9,99.6], 100, 50], [[0,100,200], [.25,.31,.42], .25, .8],
    [[0,30,90], [100,99,95], 100, 50]])
    assert.equal(mm(t, y, nova, lim).modelo, 'acelerando', y.join(' '));
  assert.equal(mm([0,30,60], [100,99.4,99.2], 100, 50).modelo, 'desacelerando');
});
teste('peça já usada na hora 0: curva', () => { const p = mm([0,100,200], [93,92.5,91.5], 100, 90); assert.equal(p.modelo, 'acelerando'); perto(p.previsto, 100); });
teste('disparou no fim (mais fechada que t²): usa t³', () => { const p = mm([0,100,200], [100,99.9,99.2], 100, 90); perto(p.previsto, 264, 15); });

/* ---- medidas estranhas */
teste('valor que volta na última: reta, sem número absurdo', () => { const p = mm([0,100,200], [100,98.5,98.8], 100, 90); assert.equal(p.modelo, 'reta'); perto(p.previsto, 1417); assert.ok(p.pior < p.previsto); });
teste('só medidas subindo: sem desgaste', () => { const p = mm([0,100,200], [100,100.1,100.3], 100, 90); assert.equal(p.modelo, 'sem desgaste'); assert.equal(p.previsto, null); assert.equal(situacao(p, null, null), 'ok'); });
teste('medidas iguais: sem desgaste', () => { const p = mm([0,100,200], [95,95,95], 100, 90); assert.equal(p.previsto, null); assert.equal(p.pior, null); });
teste('todas na mesma hora: sem previsão', () => assert.equal(mm([0,0,0], [100,99.9,99.8], 100, 90).modelo, 'sem previsão'));
teste('mesma hora repetida: usa a média', () => perto(mm([0,100,100], [100,98.9,99.1], 100, 90).previsto, 900));
teste('leitura repetida 1 h depois não dispara alarme', () => { const p = mm([0,100,200,201], [100,99,98,97.95], 100, 90); assert.equal(p.modelo, 'reta'); assert.ok(p.pior > 450); });
teste('3 medidas, as 2 últimas coladas: não inventa curva', () => assert.equal(mm([0,100,101], [100,99.1,98.8], 100, 90).modelo, 'reta'));
teste('fora de ordem dá o mesmo resultado', () => perto(mm([200,0,100], [98,100,99.5], 100, 90).previsto, mm([0,100,200], [100,99.5,98], 100, 90).previsto, 1e-6));
teste('horímetro antigo (15.000 h) = hora 0 na 1ª medida', () => perto(mm(H.map(h => h + 15000), Y, 100, 50).previsto, ref(6).previsto, 1e-3));
teste('entrada vazia ou com texto inválido não quebra', () => { assert.equal(mm([], [], 100, 90).modelo, 'sem previsão'); assert.equal(mm([0, NaN], [100, 99], 100, 90).n, 1); assert.equal(mm([0,1], [1,2], 5, 5).n, 0); });

/* ---- ruído com muitas medidas */
teste('10 pontos retos com ruído forte (±0,5 mm): curva falsa em menos de 10%', () => {
  let falsas = 0, perigo = 0; const N = 1000, t = Array.from({length: 10}, (_, i) => i*30);
  for (let i = 0; i < N; i++) { const p = mm(t, t.map(v => 100 - .02*v + ruido(.5)), 100, 90); if (p.modelo !== 'reta') falsas++; if (p.pior > 230) perigo++; }
  assert.ok(falsas < .1*N, falsas + ' falsas'); assert.ok(perigo < .03*N, perigo + ' com pior caso depois do real');
});
teste('10 pontos t² com ruído: sempre curva e pior caso antes do real', () => {
  const t = Array.from({length: 10}, (_, i) => i*49), fim = Math.sqrt(10/.25e-4) - t[9];
  for (let i = 0; i < 300; i++) { const p = mm(t, t.map(v => 100 - .25e-4*v*v + ruido(.1)), 100, 90); assert.equal(p.modelo, 'acelerando'); assert.ok(p.pior <= fim); }
});

/* ---- troca de peça, corrente, limite, cores, horas por dia, gráfico */
teste('1 medida após a troca usa o ritmo da peça anterior', () => { const p = mm([0], [100], 100, 90, {ritmoAnterior: .02}); assert.equal(p.modelo, 'peça anterior'); perto(p.previsto, 500); perto(p.pior, 333.3); });
teste('corrente (%): 1 mm na trena é o mínimo para curva', () => { perto(minimoCurva({tipo:'corrente', passo:152.4, n_passos:10, nominal:0, limite:3}), .0656, .001); });
teste('passou do limite: vermelho e zero', () => { const p = mm([0,100], [100,89.9], 100, 90); assert.ok(p.passou); assert.equal(p.previsto, 0); assert.equal(p.pior, 0); assert.equal(situacao(p, 0, 0), 'critico'); });
teste('cores', () => {
  const p = {passou: false, inicial: false, modelo: 'reta', vida: .3};
  assert.equal(situacao(p, 100, 60), 'ok'); assert.equal(situacao(p, 40, 25), 'atencao'); assert.equal(situacao(p, 7, 5), 'critico');
  assert.equal(situacao(p, 10, 6), 'atencao'); assert.equal(situacao({...p, vida: .6}, 10, 6), 'critico');
  assert.equal(situacao({...p, inicial: true}, 5, 3), 'ok'); assert.equal(situacao({...p, modelo: 'sem desgaste', vida: .9}, null, null), 'atencao');
});
teste('faltam 5 h e sem h/dia: usa 24 h/dia e dá vermelho (era "OK")', () => {
  const p = mm([0,16], [100,92.4], 100, 90), hpd = horasPorDia(16, 0, null); assert.equal(hpd, 24);
  assert.equal(situacao(p, p.previsto/hpd, p.pior/hpd), 'critico'); assert.equal(horasPorDia(112, 7, 24), 16); assert.equal(horasPorDia(500, 20, null), 24);
});
teste('curvas do gráfico: previsto e pior chegam no limite na hora certa, pior sempre à frente', () => {
  const casos = [ref(2), ref(3), ref(6), mm([0,100,200], [100,98,97.2], 100, 90), mm([0,100,200], [100,98.5,98.8], 100, 90), mm([0,100,200], [.25,.31,.42], .25, .8)];
  const fim = [100,200,500,200,200,200], lim = [50,50,50,90,90,.8];
  casos.forEach((p, i) => {
    perto(p.curva(fim[i] + p.previsto), lim[i], 1e-3); perto(p.curvaPior(fim[i] + p.pior), lim[i], 1e-3);
    const s = lim[i] === .8 ? 1 : -1; let ant = -Infinity;
    for (let k = 0; k <= 50; k++) { const x = fim[i] + p.pior*k/50, c = s*p.curva(x), q = s*p.curvaPior(x);
      assert.ok(q >= c - 1e-6, `caso ${i}: pior atrás do previsto`); assert.ok(c >= ant - 1e-9, `caso ${i}: curva voltou`); ant = c; }
  });
});
teste('nunca: pior depois do previsto, NaN ou curva que volta (5.000 sorteios)', () => {
  for (let i = 0; i < 5000; i++) {
    const n = 2 + Math.floor(rnd()*9), t = [0]; while (t.length < n) t.push(t[t.length-1] + Math.floor(rnd()*60));
    const cresce = rnd() < .5, y = t.map(v => 100 + (cresce ? 1 : -1)*v*.03*rnd()*2), p = mm(t, y, 100, cresce ? 110 : 90);
    for (const v of [p.previsto, p.pior]) assert.ok(v === null || (v >= 0 && Number.isFinite(v)), 'valor ' + v);
    if (p.previsto != null) assert.ok(p.pior != null && p.pior <= p.previsto + 1e-9);
    if (p.pior === 0 && !p.passou) assert.equal(p.previsto, 0);
  }
});
if (!process.exitCode) console.log(`\n${feitos} testes, todos passaram.`);
