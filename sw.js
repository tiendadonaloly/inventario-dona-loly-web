const CACHE = 'dona-loly-web-v15';
const CACHE_PREFIX = 'dona-loly-web-';
const CORE = ['./', './index.html', './visual-theme.css', './dashboard-layout.css', './dashboard-layout.js', './manifest.webmanifest', './pwa.js', './icon.svg', './icon-192.png', './icon-512.png', './apple-touch-icon.png', './transfermovil-qr.png', './delete-controls.js', './dona-loly-logo.webp'];
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(CACHE_PREFIX) && key !== CACHE).map(key => caches.delete(key))
  )).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || new URL(request.url).origin !== self.location.origin) return;
  event.respondWith(caches.match(request).then(cached => {
    if (cached) return cached;
    return fetch(request).then(response => {
      if (response && response.ok) {
        const copy = response.clone();
        caches.open(CACHE).then(cache => cache.put(request, copy));
      }
      return response;
    }).catch(() => {
      if (request.mode === 'navigate') return caches.match('./index.html');
      return new Response('Recurso no disponible sin conexión', {status: 503, headers: {'Content-Type':'text/plain; charset=utf-8'}});
    });
  }));
});
