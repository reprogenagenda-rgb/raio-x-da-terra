// instalação na tela inicial: mostra os botões só quando o celular oferece
var pedidoInstalar = null, botoesInstalar = ['instalar', 'cv-instalar'].map(function (i) { return document.getElementById(i); }).filter(Boolean);
if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  navigator.serviceWorker.register('./sw.js').catch(console.warn);
}
function mostrarInstalar(sim) { botoesInstalar.forEach(function (b) { b.hidden = !sim; }); }
window.addEventListener('beforeinstallprompt', function (ev) { ev.preventDefault(); pedidoInstalar = ev; mostrarInstalar(true); });
botoesInstalar.forEach(function (b) { b.onclick = function () { mostrarInstalar(false); if (pedidoInstalar) { pedidoInstalar.prompt(); pedidoInstalar = null; } }; });
window.addEventListener('appinstalled', function () { mostrarInstalar(false); });
