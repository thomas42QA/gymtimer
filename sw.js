/* GYM TIMER — service worker
   Network-first: met internet krijg je altijd de nieuwste versie,
   zonder internet (in de gym) valt hij terug op de opgeslagen versie.
   Verhoog VERSION bij elke release. */
const VERSION = 'v3';
const CACHE_NAME = 'gym-timer-' + VERSION;
const ASSETS = [
  './',
  './index.html',
  './sounds/tick.wav',
  './sounds/go.wav',
  './sounds/rest.wav',
  './sounds/bell.wav'
];

self.addEventListener('install', (e) => {
  self.skipWaiting(); // nieuwe versie meteen actief maken
  e.waitUntil(
    caches.open(CACHE_NAME).then((c) => c.addAll(ASSETS)).catch(() => {})
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;

  e.respondWith(
    fetch(req, { cache: 'no-store' })
      .then((res) => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then((c) => c.put(req, copy));
        }
        return res;
      })
      .catch(() =>
        caches.match(req, { ignoreSearch: true })
          .then((r) => r || (req.mode === 'navigate' ? caches.match('./index.html') : undefined))
      )
  );
});
