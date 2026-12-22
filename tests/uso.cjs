// Uso da terra declarado: ZIP + shapefile + áreas. Uso: node tests/uso.cjs [index.html]
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),path=require('path'),assert=require('node:assert/strict');
const h=fs.readFileSync(process.argv[2]||path.join(__dirname,'../index.html'),'utf8'),scripts=[...h.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const ctx=vm.createContext({console,Math,Date,setTimeout,clearTimeout,Uint8Array,DataView,escape,decodeURIComponent});ctx.window=ctx;ctx.self=ctx;for(const i of [1,2])vm.runInContext(scripts[i],ctx);
const {USO,GEO:G}=ctx.RAIOX,z=22+1,o=G.utm(-47.4785,-1.7825,23);
const p=(x,y)=>G.utmInv(o[0]+x,o[1]+y,23),ret=(x0,y0,x1,y1)=>[p(x0,y0),p(x0,y1),p(x1,y1),p(x1,y0),p(x0,y0)]; // horário
function shp(polys){const rs=polys.map((rings,i)=>{const n=rings.reduce((s,r)=>s+r.length,0),b=Buffer.alloc(8+44+4*rings.length+16*n);b.writeUInt32BE(i+1,0);b.writeUInt32BE((b.length-8)/2,4);b.writeUInt32LE(5,8);b.writeUInt32LE(rings.length,44);b.writeUInt32LE(n,48);let k=0,q=52+4*rings.length;rings.forEach((r,j)=>{b.writeUInt32LE(k,52+4*j);r.forEach(c=>{b.writeDoubleLE(c[0],q);b.writeDoubleLE(c[1],q+8);q+=16;});k+=r.length;});return b;});const c=Buffer.alloc(100);c.writeUInt32BE(9994,0);c.writeUInt32LE(5,32);return Buffer.concat([c,...rs]);}
function dbf(rows){const f=[['cod_imovel',60],['nom_tema',80]],rec=1+140,c=Buffer.alloc(32+64+1);c[0]=3;c.writeUInt32LE(rows.length,4);c.writeUInt16LE(c.length,8);c.writeUInt16LE(rec,10);f.forEach(([n,t],i)=>{c.write(n,32+32*i);c.write('C',43+32*i);c[48+32*i]=t;});c[96]=13;return Buffer.concat([c,...rows.map(r=>{const b=Buffer.alloc(rec,' ');b.write(r[0],1);b.write(r[1],61,'utf8');return b;})]);}
function zip(fs_){const L=[],C=[];let off=0;for(const [n,d,raw] of fs_){const nb=Buffer.from(n),z_=raw?d:zlib.deflateRawSync(d),l=Buffer.alloc(30);l.writeUInt32LE(0x04034b50,0);l.writeUInt16LE(nb.length,26);const e=Buffer.alloc(46);e.writeUInt32LE(0x02014b50,0);e.writeUInt16LE(raw?0:8,10);e.writeUInt32LE(z_.length,20);e.writeUInt32LE(d.length,24);e.writeUInt16LE(nb.length,28);e.writeUInt32LE(off,42);L.push(l,nb,z_);C.push(e,nb);off+=30+nb.length+z_.length;}const cd=Buffer.concat(C),f=Buffer.alloc(22);f.writeUInt32LE(0x06054b50,0);f.writeUInt16LE(fs_.length,8);f.writeUInt16LE(fs_.length,10);f.writeUInt32LE(cd.length,12);f.writeUInt32LE(off,16);return Buffer.concat([...L,cd,f]);}
const ab=b=>{const u=new Uint8Array(b.length);u.set(b);return u.buffer;};
const A='PA-1503507-'+'A'.repeat(32),B='PA-1503507-'+'B'.repeat(32);
const cam=(n,tema,polys,cod=A)=>[[n+'.shp',shp(polys)],[n+'.dbf',dbf(polys.map(()=>[cod,tema]))]];
// imóvel 400x250 m = 10 ha; RL 4 ha com furo de 0,25 ha; APP em 2 temas sobrepostos (1 ha); veg 3 ha; consolidada 7 ha
const temas=[...cam('Area_do_Imovel','Área do Imóvel',[[ret(0,0,400,250)]]),
 ...cam('Reserva_Legal','Reserva Legal Proposta',[[ret(0,0,160,250),ret(50,50,100,100).reverse()]]),
 ...cam('APP','Área de Preservação Permanente Total',[[ret(0,0,40,250)]]),...cam('APP_VEG','Área de Preservação Permanente em Vegetação Nativa',[[ret(0,0,40,100)]]),
 ...cam('Cobertura','Remanescente de Vegetação Nativa',[[ret(0,0,120,250)]]),...cam('Consolidada','Área Consolidada',[[ret(120,0,430,250)]])];
const perto=(a,b,t=.002)=>assert(Math.abs(a-b)<t,a+' != '+b);
const Z=zip(temas),imp=USO.importar(ab(Z),A),per=USO.perimetro(imp);
let r=USO.calcular(imp,per,{mf:.26,temProdes:true,desmatamento:[{type:'Polygon',coordinates:[ret(140,0,200,100)]}]});
const q=id=>r.quadro.find(g=>g.id===id).ha;
perto(r.total_ha,10);perto(q('rl'),3.75);perto(q('app'),1);perto(q('veg'),3);perto(q('cons'),7);perto(r.fora_ha,.75);
perto(r.rl_veg,2.75);perto(r.rl_cons,1);perto(r.rl_desm,.2);perto(r.cons_desm,.6);perto(r.app_desm,0);perto(r.sem_uso,0);
assert(r.alertas.some(a=>/art\. 67/.test(a.t)));assert(r.alertas.some(a=>a.cor==='vermelho'&&/Reserva Legal/.test(a.t)));
r=USO.calcular(imp,per,{mf:9});assert(r.alertas.some(a=>/80%/.test(a.t)&&a.cor==='amarelo'));assert.equal(r.rl_desm,null);assert(r.alertas.some(a=>/PRODES não respondeu/.test(a.t)));
// ZIP dentro de ZIP (base do município) com outro imóvel misturado
const outro=cam('RESERVA_LEGAL','Reserva Legal Averbada',[[ret(900,0,1000,100)]],B),mun=zip([['imovel.zip',zip(temas),true],['RESERVA.zip',zip(outro)]]);
const m=USO.importar(ab(mun),A);assert.equal(m.feicoes.length,imp.feicoes.length);assert.equal(m.codigo,A);
assert.throws(()=>USO.importar(ab(mun),''),/2 imóveis/);assert.throws(()=>USO.importar(ab(Z),B),/outro imóvel/);
assert.throws(()=>USO.importar(ab(Buffer.from('nada de zip aqui, so texto comum')),A),/ZIP/);assert.throws(()=>USO.importar(ab(zip([['a.txt',Buffer.from('x')]])),A),/shapefile/);
// descompactador contra o zlib: fixo, dinâmico, sem compressão
const rnd=Buffer.from(Array.from({length:70000},(_,i)=>(i*7919^(i>>3))&255)),txt=Buffer.from('Reserva Legal APP '.repeat(9000));
for(const d of [rnd,txt,Buffer.from('a')])for(const op of [{level:0},{level:1},{level:9},{strategy:zlib.constants.Z_FIXED}])assert(Buffer.compare(Buffer.from(USO.inflar(new Uint8Array(zlib.deflateRawSync(d,op)),d.length)),d)===0);
assert.equal(USO.grupo('Curso d’água natural de até 10 metros'),'hid');assert.equal(USO.grupo('ARL Averbada'),'rl');assert.equal(USO.grupo('AREA_CONSOLIDADA'),'cons');
if(process.env.GRAVAR_ZIP)fs.writeFileSync(process.env.GRAVAR_ZIP,Z);
console.log('Uso da terra: ZIP, shapefile, áreas, cruzamentos e recusas OK');
