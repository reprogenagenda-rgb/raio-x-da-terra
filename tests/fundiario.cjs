// Sobreposições, ficha e montagem da busca. Dados fictícios.
const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('node:assert/strict');
const h=fs.readFileSync(process.argv[2]||path.join(__dirname,'../index.html'),'utf8'),sc=[...h.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
sc.forEach(x=>new vm.Script(x));
const c=vm.createContext({console,Math,Date,setTimeout,clearTimeout});c.window=c;c.self=c;for(const i of[1,2])vm.runInContext(sc[i],c);
const R=c.RAIOX,G=R.GEO,o=G.utm(-47.47,-1.78,23),p=(x,y)=>G.utmInv(o[0]+x,o[1]+y,23),q=(a,b,d,e)=>({type:'Polygon',coordinates:[[p(a,b),p(a,e),p(d,e),p(d,b),p(a,b)]]});
const a=(camada,rotulo,geom,at={},fonte='iterpa')=>({camada,rotulo,geom,atributos:at,fonte,relacao:'sobrepõe',tema:'t'});
const res={geometria:q(0,0,500,200),fontes:{iterpa:{ok:true},sicar:{ok:true}},car_entrada:{atributos:{cod_imovel:'MEU'}},achados:[
 a('sicar','VIZ',q(450,0,900,200),{cod_imovel:'VIZ'},'sicar'),a('sicar','MEU',q(0,0,500,200),{cod_imovel:'MEU'},'sicar'),a(98,'SITIO A',q(0,0,500,195),{situacimov:'REGISTRADA',registrom:'123'}),
 a(98,'GLEBA X',q(-900,-900,900,900)),a(93,'777',q(499,0,700,200),{processo:777}),a(73,'GLEBA X',q(-900,-900,900,900),{matricula:'27'})]};
const cf=R.conflitos(res);assert.equal(cf.length,2);assert.equal(cf[0].rotulo,'VIZ');assert(Math.abs(cf[0].ha-1)<.002&&Math.abs(cf[0].pct-10)<.02);assert(cf[1].mesmo);assert(G.dentro(G.pontoDentro(cf[0].geom),G.polys(cf[0].geom)));
let f=R.ficha(res,cf);const L=k=>f.linhas.filter(x=>x.rot===k).map(x=>x.val).join('|');
assert.match(L('Terra em nome de'),/União: GLEBA X, matrícula 27/);assert.match(L('Sinal de título'),/matrícula 123/);assert.match(L('Sobreposição'),/^1 encontrada.*1,00 ha/);assert(!f.caminho.some(x=>/INCRA\.$/.test(x)&&/georref/.test(x)));
res.fontes.sicar.ok=false;res.achados=[];f=R.ficha(res,[]);assert.match(L('Sobreposição'),/SICAR não respondeu/);assert.equal(f.linhas.find(x=>x.rot==='Sobreposição').cor,'cinza');
f=R.ficha({geometria:{type:'Point',coordinates:p(0,0)},achados:[],fontes:res.fontes},[]);assert.match(L('Sobreposição'),/perímetro/);
const B=t=>R.consultasBusca(t);
assert.equal(B('processo 2021/123').q[0].where,'processo=2021123');assert.equal(B('62304091').tipo,'processo');assert.equal(B('Lote 21').q[0].where,"numlote='21'");assert.equal(B('9501063010601').tipo,'código do imóvel (INCRA)');assert(B('ab').erro);
const w=B("Paraíso' OR 1=1 --").q;assert(w.every(x=>(x.where.match(/'/g)||[]).length===2));assert(B('Paraíso').q[0].where.includes("'%P_R__S_%'"));
for(const x of R.CAMADAS)assert(!x.campos.some(k=>/interess|^rt$|respons/.test(k)),x.tema);
// INCRA: dentro de parcela maior, parcela contida e formas de regularização
{const it=(n,g)=>Object.assign(a('incra-tit',n,g,{parcelaco:'x'+n,area_ha:99,status:'em titulação',datasubmi:'2013-11-20'},'incra'),{pct:97});
const x={geometria:q(0,0,500,200),fontes:{iterpa:{ok:true},sicar:{ok:true},incra:{ok:true}},achados:[it('MAIOR',q(-600,0,500,200)),it('PARTE',q(0,0,200,200)),it('CRUZA',q(400,-300,900,200)),a(73,'GLEBA X',q(-900,-900,900,900),{})]};
const k=R.conflitos(x),g=n=>k.find(z=>z.rotulo===n);assert(g('MAIOR').dentro&&g('MAIOR').mesmo);assert.match(g('PARTE').nome,/^Parte da área/);assert(!g('CRUZA').mesmo);
const fi=R.ficha(x,k);assert(fi.federal&&fi.titulacao);assert(fi.linhas.some(z=>z.rot==='Processo no INCRA'&&/20\/11\/2013/.test(z.val)));
const F=(r,mf,ha=50,o={})=>R.formas(r,{ha,mf,ficha:Object.assign({},fi,o)}).map(z=>z.nome).join('|'),ok={desde:'antes',outro:'nao',benef:'nao',uso:'sim'};
assert.match(F(ok,.26),/^Título gratuito\|Sem vistoria/);assert.match(F(ok,3.5),/^Venda direta com desconto\|Sem vistoria/);assert.doesNotMatch(F(ok,8),/vistoria/);assert.match(F({...ok,outro:'sim'},1),/^Venda pelo valor cheio/);assert.match(F({...ok,desde:'meio'},1),/^Venda pelo valor cheio/);
assert.match(F({...ok,desde:'depois2011'},1),/^Fora do prazo/);assert.match(F({...ok,uso:'nao'},1),/^Falta o uso/);assert.match(F(ok,1,3000),/^Acima/);assert.match(F(ok,1,50,{restrito:true}),/bloqueada/);assert.match(F({},1),/^Responda/);assert.match(F(ok,1,50,{federal:false,estadual:true}),/ITERPA/);
for(const c of R.CAM_INCRA)assert(R.explicar(c.tema),c.tema);assert(!R.CAM_INCRA.some(c=>c.campos.includes('rt')));}
// cores por tema
{const K=(t,x)=>R.classeTema(t,Object.assign({atributos:{},rotulo:'X',tema:''},x));
assert.equal(K('fund',{camada:'incra-tit'}),'tit');assert.equal(K('fund',{camada:98}),'cert');assert.equal(K('fund',{camada:98,atributos:{situacimov:'REGISTRADA'}}),'reg');assert.equal(K('fund',{camada:98,atributos:{situacimov:'NAOTITULADA'}}),'cert');
assert.equal(K('fund',{camada:98,atributos:{situacimov:'TITULADANAOREGISTRADA'}}),'tnr');assert.equal(K('fund',{camada:'incra-tit',atributos:{situacimov:'titulada, falta registrar'}}),'tnr');assert.equal(K('fund',{camada:98,rotulo:'GLEBA Y'}),null);assert.equal(K('fund',{camada:93}),'iter');assert.equal(K('fund',{camada:100}),'prot');
assert.equal(K('amb',{tema:'Desmatamento PRODES',atributos:{year:2008}}),'ant');assert.equal(K('amb',{tema:'Desmatamento PRODES',atributos:{year:2015}}),'pos');assert.equal(K('amb',{tema:'Embargo IBAMA'}),'emb');assert.equal(K('amb',{fonte:'sicar',status:'SU'}),'carsu');assert.equal(K('amb',{camada:93}),null);
for(const t of ['fund','amb'])for(const i of R.TEMAS[t].iterpa){const c=R.CAMADAS.find(x=>x.id===i);assert(c,'camada '+i);assert(K(t,{camada:i,tema:c.tema}),t+' '+c.tema);}}
// busca única e resumo
{const T=x=>R.tipoBusca(x).tipo;assert.equal(R.tipoBusca('pa1503507 8389C71ED8F34ADAB3DC74F0ECAA3D65').codigo,'PA-1503507-8389C71ED8F34ADAB3DC74F0ECAA3D65');
assert.equal(T('-1,78 -47,46'),'coord');assert.equal(T("1°47'02,5\"S 47°28'28,5\"W"),'coord');assert.equal(T('23S 224000 9802000'),'coord');assert.equal(T('UTM 23S 224000 9802000'),'coord');for(const x of ['lote 21','processo 2021/123','62304091','sitio sao luis','f63f585d-604c-4cbc-b7ad-c16f59157980'])assert.equal(T(x),'nome',x);assert.equal(T('PA-1503507-83'),'erro');
const m={rotulo:'x'},pp=R.principais({geometria:q(0,0,500,200),fontes:{iterpa:{ok:true}},achados:[a(73,'GLEBA X',q(-9,-9,900,900),{matricula:'NADA CONSTA'})],semaforo:{fundiario:{cor:'amarelo',motivos:['f']},ambiental:{cor:'vermelho',motivos:['Embargo']},credito:{cor:'verde',motivos:['c']}}},[]);
assert.equal(pp[0].t,'Embargo');assert.equal(pp[1].t,'Terra da União: GLEBA X.');assert(pp.length<=3);}
console.log('Fundiário: sobreposições, ficha e busca OK');
