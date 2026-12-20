const instalarApp = document.querySelector('#instalar');
if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  navigator.serviceWorker.register('./sw.js').catch(console.warn);
}
window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault();
  if (!instalarApp) return;
  instalarApp.hidden = false;
  instalarApp.onclick = async () => { instalarApp.hidden = true; await event.prompt(); };
});
window.addEventListener('appinstalled', () => { if (instalarApp) instalarApp.hidden = true; });
