const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2]||__dirname+'/../index.html','utf8');
for(const m of html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi))new vm.Script(m[1]);
const db={},dom={},files=[],log=[];
let full=false;
function el(){return {children:[],appendChild(n){this.children.push(n)}}}
const c=vm.createContext({document:{createElement:el},$:id=>dom[id]??=el(),localStorage:{getItem:k=>db[k]??null,setItem:(k,v)=>{if(full)throw Error();db[k]=v},removeItem:k=>delete db[k]},estado:{gps:{},modo:'medir',vertices:[]},desenharTrilha(){},aviso:s=>log.push(s),CH_TRAJ:'t',CH_MED:'m',CH_RASC:'r',CH_CONS:'c',CH_NOTAS:'n',CH_VIST:'v',CH_PROPS:'p',CH_PONTOS:'pt',lerProps:()=>[],lerMedidas:()=>[],R:{VERSAO:'teste'},baixar:(n,v)=>files.push(JSON.parse(v)),tipoMed:'gps',gpsTempo:()=>5,medDrag:null,medEditId:null,quandoBR:String,fmtDist:String,dLinha:()=>10,confirm:()=>true})
function part(a,b){const i=html.indexOf(a),j=html.indexOf(b,i+1);assert(i>=0&&j>i);vm.runInContext(html.slice(i,j),c)}
part('  function lerLS','  function classe(');part('  function pontoValido','  function verticesValidos');
if(html.includes('var CH_CAMINHO'))part('  var CH_CAMINHO','  function pontoTrilha');
part("  $('b-trilha').onclick","  $('b-trilha-analisar').onclick");
part('  function temRascunho','  function limparRascunho');
c.todosUsos=f=>f([]);part("  $('b-exportar').onclick","  $('b-exportar-kml').onclick");
part(html.includes('function pendenciaCampo')?'  function pendenciaCampo':"  $('med-backup').onclick",'  function pontoRapido');
let pts=[[1,1],[1.001,1],[1.002,1.002]]
db.t=JSON.stringify(Array.from({length:31},(_,id)=>({id,pontos:pts})));
dom['b-trilha'].onclick();c.estado.trilha.pontos=pts;full=true;dom['b-trilha'].onclick();
assert.match(log.at(-1),/Falha/);assert.equal(JSON.parse(db.t).length,31);
full=false;dom['b-trilha'].onclick();assert.equal(JSON.parse(db.t).length,32);
c.estado.trilha=null;c.listarCaminhadas();assert.equal(dom.caminhadas.children.length,32);
dom.caminhadas.children[0].children[2].onclick();assert.deepEqual(files.pop().geometry.coordinates,pts);
c.gpsMed={status:'gravando',segs:[pts,[[2,2],[2.01,2.01]]]};c.persistirRascunho();
dom['med-backup'].onclick();dom['b-exportar'].onclick();
for(const f of files){assert.equal(f.trajetos.length,32);assert.deepEqual(f.rascunho.gps.segs,c.gpsMed.segs)}
db.t='corrompido';assert.equal(c.salvarCaminhada({pontos:pts}),false);assert.equal(db.t,'corrompido');
console.log('Histórico, falha, nova tentativa, GeoJSON e backups OK')
