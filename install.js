if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  navigator.serviceWorker.register('./sw.js').catch(console.warn);
}
const instalarApp = document.querySelector('#instalar');
window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault();
  instalarApp.hidden = false;
  instalarApp.onclick = async () => {
    instalarApp.hidden = true;
    await event.prompt();
  };
});
window.addEventListener('appinstalled', () => instalarApp.hidden = true);
