// Gera publicar/worker-completo.js: o servidor com a página embutida, num arquivo só,
// pronto para colar no editor do painel do Cloudflare.   Uso:  node scripts/montar.mjs
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const html = readFileSync('app/index.html', 'utf8');
const worker = readFileSync('app/worker.js', 'utf8');
const importacao = "import HTML from './index.html';";
if (!worker.includes(importacao)) throw new Error('Linha de importação do HTML não encontrada em app/worker.js');

mkdirSync('publicar', { recursive: true });
writeFileSync('publicar/worker-completo.js',
  '// ARQUIVO GERADO AUTOMATICAMENTE por scripts/montar.mjs — não edite aqui.\n' +
  '// Edite app/index.html (tela) ou app/worker.js (servidor) e rode: node scripts/montar.mjs\n' +
  worker.replace(importacao, 'const HTML = ' + JSON.stringify(html) + ';'));
console.log('publicar/worker-completo.js gerado.');
