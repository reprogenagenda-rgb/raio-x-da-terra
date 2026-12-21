const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2]||require('node:path').join(__dirname,'../index.html'),'utf8');
const ui=html.slice(html.indexOf('  var seguindo=false'),html.indexOf('  function aplicarRotacao()'));
assert(ui.includes('function rumoTela'));
const el={},listeners={};
const ctx=vm.createContext({window:{DeviceOrientationEvent:{},screen:{orientation:{angle:0}},addEventListener:(k,f)=>listeners[k]=f,removeEventListener:k=>delete listeners[k]},document:{addEventListener(){}},estado:{rotacao:0},medDrag:null,$:k=>el[k]??={classList:{toggle(){}},setAttribute(a,v){this[a]=v}},aviso(){},setTimeout(){},clearTimeout(){}});
vm.runInContext(html.match(/function anguloNorm[^\n]+/)[0]+'\n'+ui+'\nfunction aplicarRotacao(){atualizarBussola()}\n'+html.match(/\$\('b-norte'\).onclick=[^\n]+/)[0],ctx);
(async()=>{
ctx.atualizarBussola();assert(el['b-norte'].hidden);
assert.equal(ctx.rumoTela({absolute:false,alpha:90},0),null);
assert.equal(ctx.rumoTela({absolute:true,alpha:270},0),-90);
assert.equal(ctx.rumoTela({webkitCompassHeading:90},90),0);
await ctx.alternarDirecao();assert(ctx.seguindo);
listeners.deviceorientationabsolute({absolute:true,alpha:270});assert.equal(ctx.estado.rotacao,-90);
assert(!el['b-norte'].hidden);el['b-norte'].onclick();assert.equal(ctx.estado.rotacao,0);assert(el['b-norte'].hidden);assert.equal(Object.keys(listeners).length,0);
ctx.window.DeviceOrientationEvent.requestPermission=async()=>'denied';await ctx.alternarDirecao();assert(!ctx.seguindo);console.log('Bússola simulada OK');
})().catch(e=>{console.error(e);process.exitCode=1});
