const prefix = 'raiox-terra-' + self.registration.scope;
const cacheName = prefix + '0.5.0-1';
const files = ['./','./index.html','./install.js','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
const urls = files.map(path => new URL(path, self.registration.scope).href);
self.addEventListener('install', event => event.waitUntil(
  caches.open(cacheName).then(cache => cache.addAll(files)).then(() => self.skipWaiting())
));
self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const key of await caches.keys()) {
    if (key.startsWith(prefix) && key !== cacheName) await caches.delete(key);
  }
  await self.clients.claim();
})()));
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET' || !urls.includes(event.request.url)) return;
  event.respondWith(fetch(event.request).then(response => {
    if (!response.ok) throw Error('Indisponível');
    const copy = response.clone();
    caches.open(cacheName).then(cache => cache.put(event.request, copy)).catch(() => {});
    return response;
  }).catch(async () => (await caches.open(cacheName)).match(event.request)));
});
