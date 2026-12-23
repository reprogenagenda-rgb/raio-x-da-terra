// Trava: nada novo no app pode ficar fora da nuvem sem alguém decidir. Compara app, banco e versão.
const fs = require('fs'), path = require('path'), raiz = path.join(__dirname, '..'), ler = f => fs.readFileSync(path.join(raiz, f), 'utf8');
const app = ler('index.html'), sql = fs.readdirSync(path.join(raiz, 'nuvem')).filter(f => /\.sql$/.test(f)).map(f => ler('nuvem/' + f)).join('\n'), erros = [];
const SOBE = ['consultas', 'medidas', 'pontos', 'propriedades', 'trajetos', 'notas', 'vistoria', 'docs', 'formas'].map(x => 'raiox.v1.' + x);
const FICA = { // chave: por que fica só no aparelho
  'raiox.campo.offline': 'preferência', 'raiox.migracao050': 'controle interno', 'raiox.propriedades.v1': 'formato antigo, já convertido', 'raiox.versao': 'controle interno',
  'raiox.v1.camadas': 'preferência de tela', 'raiox.v1.legmin': 'preferência de tela', 'raiox.v1.dicasegurar': 'preferência de tela', 'raiox.v1.fechado': 'tela deste aparelho',
  'raiox.v1.nuvem': 'entrada deste aparelho; nunca pode subir', 'raiox.v1.rascunho.medicao': 'rascunho; sobe quando vira medida', 'raiox.v1.caminhada.pendente': 'em gravação; sobe quando vira trajeto' };
const GUARDA = { usos: 'sobe', fotos: 'só no aparelho, por decisão', mapas: 'imagem que o app refaz' };
const chaves = new Set((app.match(/(['"])raiox\.[A-Za-z0-9.]+\1/g) || []).map(x => x.slice(1, -1)));
chaves.forEach(k => { if (!SOBE.includes(k) && !FICA[k]) erros.push('dado novo sem decisão sobre a nuvem: ' + k); });
SOBE.concat(Object.keys(FICA)).forEach(k => { if (!chaves.has(k)) erros.push('sumiu do app: ' + k); });
[...app.matchAll(/createObjectStore\('(\w+)'/g)].forEach(m => { if (!GUARDA[m[1]]) erros.push('guarda nova sem decisão sobre a nuvem: ' + m[1]); });
// o que o app envia de fato, pelas listas que ele usa
const consts = {}; [...app.matchAll(/(CH_[A-Z]+) ?= ?'(raiox\.[^']+)'/g)].forEach(m => { consts[m[1]] = m[2]; });
const corpo = n => { const i = app.indexOf('function ' + n + '('); return i < 0 ? '' : app.slice(i, app.indexOf('}; }', i) + 4); };
const pares = [...(corpo('nvListas') + corpo('nvMapas')).matchAll(/(\w+): ?(CH_[A-Z]+|'raiox[^']+')/g)].map(m => [m[1], consts[m[2]] || m[2].replace(/'/g, '')]);
SOBE.forEach(k => { if (!pares.some(p => p[1] === k)) erros.push('o app não envia: ' + k); });
const tipos = (/tipo in \(([^)]+)\)/.exec(sql) || ['', ''])[1].replace(/'/g, '').split(',');
pares.map(p => p[0]).concat('uso').forEach(t => { if (!tipos.includes(t)) erros.push('o banco recusa o tipo: ' + t); });
[...app.matchAll(/nvPedir\('(\w+)'/g)].forEach(m => { if (!sql.includes('public.raiox_' + m[1] + '(')) erros.push('função que o banco não tem: ' + m[1]); });
['enviar', 'baixar'].forEach(f => { if (!new RegExp('public\\.raiox_' + f + '\\([^)]*\\) set statement_timeout').test(sql)) erros.push('sem tempo ampliado: ' + f); });
const v = (/R\.VERSAO = '([\d.]+)'/.exec(app) || [])[1]; if (JSON.parse(ler('version.json')).version !== v || !ler('sw.js').includes("'" + v + '-') || !ler('README.md').includes('Novidades ' + v)) erros.push('versão desencontrada entre os arquivos');
if (erros.length) { console.error('NUVEM DESENCONTRADA:\n- ' + erros.join('\n- ')); process.exit(1); }
console.log('nuvem: ' + pares.length + ' listas e ' + tipos.length + ' tipos conferem com o app ' + v);
