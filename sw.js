const prefix = 'raiox-terra-' + self.registration.scope;
const cacheName = prefix + '0.20.0-1';
const files = ['./','./index.html','./install.js','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
const urls = files.map(path => new URL(path, self.registration.scope).href);
const entry = urls[1];
function appNavigation(request) {
  if (request.mode !== 'navigate') return false;
  const url = new URL(request.url), scope = new URL(self.registration.scope);
  return url.origin === scope.origin && (url.pathname === scope.pathname || url.pathname === new URL(entry).pathname);
}
self.addEventListener('install', event => event.waitUntil(
  caches.open(cacheName).then(cache => cache.addAll(urls.map(url => new Request(url, {cache:'reload'})))).then(() => self.skipWaiting())
));
self.addEventListener('activate', event => event.waitUntil((async () => {
  // Remove only caches of this particular app; never clear its data store.
  for (const key of await caches.keys()) if (key.startsWith(prefix) && key !== cacheName) await caches.delete(key);
  await self.clients.claim();
})()));
self.addEventListener('fetch', event => {
  const req = event.request;
  // arquivo mandado de outro aplicativo pelo Compartilhar: guarda e abre o app com ele
  if (req.method === 'POST' && new URL(req.url).pathname === new URL('./receber', self.registration.scope).pathname) {
    event.respondWith((async () => {
      let ok = '0';
      try {
        const f = (await req.formData()).get('arquivo');
        if (f && f.size) {
          const c = await caches.open('raiox-recebido');
          await c.put(new URL('./arquivo-recebido', self.registration.scope).href, new Response(f, {headers:{'X-Nome':encodeURIComponent(f.name || 'arquivo.kml')}}));
          ok = '1';
        }
      } catch (e) {}
      return Response.redirect(new URL('./?arquivo=' + ok, self.registration.scope).href, 303);
    })());
    return;
  }
  if (req.method !== 'GET') return;
  const nav = appNavigation(req);
  if (!nav && !urls.includes(req.url)) return;
  const key = nav ? entry : req.url;
  event.respondWith((async () => {
    const cache = await caches.open(cacheName);
    try {
      const response = await fetch(req, {cache:'no-cache'});
      if (!response.ok) throw Error('Indisponível');
      // Only cache a full HTML navigation at the canonical app key.
      if (!nav || (response.headers.get('content-type') || '').includes('text/html')) {
        try { await cache.put(key, response.clone()); } catch(e) {}
      }
      return response;
    } catch (e) {
      return (await cache.match(key)) || new Response('Aplicativo indisponível sem internet.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}});
    }
  })());
});
