// Regras da nuvem: assinatura, privacidade, junção e decisão. Uso: node tests/nuvem.cjs [index.html]
const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('node:assert/strict');
const h=fs.readFileSync(process.argv[2]||path.join(__dirname,'../index.html'),'utf8'),scripts=[...h.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const ctx=vm.createContext({console,Math,Date,setTimeout,clearTimeout,Uint8Array,DataView,escape,decodeURIComponent});ctx.window=ctx;ctx.self=ctx;for(const i of [1,2])vm.runInContext(scripts[i],ctx);
const N=ctx.RAIOX.NUVEM,J=x=>JSON.parse(JSON.stringify(x));
assert.equal(N.assinar('med',{b:1,a:[1,{d:2,c:null}]}),N.assinar('med',{a:[1,{c:null,d:2}],b:1}));assert.notEqual(N.assinar('med',{a:1}),N.assinar('med',{a:2}));
assert.equal(N.assinar('uso',{id:1,verif:{quando:'a',itens:[]}}),N.assinar('uso',{id:1,verif:{quando:'b',itens:[]}}));assert.notEqual(N.assinar('uso',{verif:{quando:'a',itens:[]}}),N.assinar('uso',{verif:{quando:'a',itens:[1]}}));
const p={id:'p',nome:'Sítio',proprietario:'Fulano de Tal',itens:[{codigo:'A',nome:'fulano  de tal'},{codigo:'B',nome:'Lote'}]},l=N.limpar('prop',p);
assert(!/fulano/i.test(JSON.stringify(l)));assert.equal(l.itens[1].nome,'Lote');assert.equal(p.proprietario,'Fulano de Tal');
assert.deepEqual(J(N.limpar('nota',{t:'a\u0000b\\u0000 c'})),{t:'ab\\u0000 c'});
assert.deepEqual(J(N.juntar('prop',{id:'p',nome:'L',municipio:'',itens:[{codigo:'A',x:1},{codigo:'C'}]},{id:'p',nome:'R',municipio:'Irituia',itens:[{codigo:'A',x:2},{codigo:'B'}]})),{id:'p',nome:'L',municipio:'Irituia',itens:[{codigo:'A',x:1},{codigo:'B'},{codigo:'C'}]});
assert.match(N.juntar('nota',{t:'um'},{t:'dois'}).t,/um[\s\S]*dois/);assert.equal(N.juntar('nota',{t:'um e dois'},{t:'dois'}).t,'um e dois');assert.deepEqual(J(N.juntar('vist',{a:'sim'},{a:'nao',b:'sim'})),{a:'sim',b:'sim'});
assert.equal(N.juntar('uso',{salvo:'2026-01-01'},{salvo:'2026-02-01'}).salvo,'2026-02-01');
const d=(ap,hr,hl,m,t)=>N.decidir({apagado:ap},hr,hl,m,t),M=h=>({h,v:1});
assert.equal(d(false,'r',null,undefined),'aplicar');assert.equal(d(false,'r','r',undefined),'marcar');assert.equal(d(false,'r','l',M('l')),'aplicar');assert.equal(d(false,'r','l',M('x')),'juntar');assert.equal(d(false,'r','l',undefined),'juntar');
assert.equal(d(false,'r',null,M('r')),'marcar'); // sumiu daqui por falta de memória: não baixa de novo nem apaga
assert.equal(d(true,'','l',M('l')),'apagar');assert.equal(d(true,'','l',M('x')),'manter');assert.equal(d(true,'','l',undefined),'manter');assert.equal(d(true,'',null,undefined),'marcar');
assert.equal(d(false,'r',null,M('r'),1),'marcar');assert.equal(d(false,'r2',null,M('r'),1),'aplicar'); // apagado aqui, mas editado no outro: volta
console.log('nuvem ok');
