/* Offline support for the kids games site.
   This file is the template. tools/build_sw.py fills in the version and the
   file list and writes sw.js at the repo root. Edit this file, not sw.js. */
const VERSION = '__VERSION__';
const CACHE = 'kg-' + VERSION;
const FILES = __FILES__;
const DONE_MARK = './__offline_ready__';
const FONT_CACHE = 'kg-fonts';

const abs = u => new URL(u, self.registration.scope).href;

async function tell(msg) {
  const all = await self.clients.matchAll({ includeUncontrolled: true });
  all.forEach(c => c.postMessage(msg));
}

/* Download everything once. Audio that an older version already saved is
   copied over instead of downloaded again. */
self.addEventListener('install', event => {
  self.skipWaiting();
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    let done = 0;
    const total = FILES.length;
    const queue = FILES.slice();
    async function worker() {
      while (queue.length) {
        const url = abs(queue.shift());
        let res = null;
        if (/\.mp3$/i.test(url)) res = await caches.match(url);
        if (!res) {
          const r = await fetch(url, { cache: 'reload' });
          if (!r.ok) throw new Error('Could not save ' + url);
          res = r.redirected ? new Response(await r.blob(), { headers: r.headers }) : r;
        }
        await cache.put(url, res);
        done++;
        if (done % 20 === 0 || done === total) tell({ type: 'offline-progress', done, total });
      }
    }
    await Promise.all([worker(), worker(), worker(), worker()]);
    await cache.put(abs(DONE_MARK), new Response(VERSION));
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('kg-') && k !== CACHE && k !== FONT_CACHE).map(k => caches.delete(k)));
    await self.clients.claim();
    tell({ type: 'offline-ready', version: VERSION });
  })());
});

/* Pages: try the network first so updates show up, fall back to the saved
   copy after 3 seconds or when offline. Audio and everything else: saved copy
   first. Google Fonts: saved the first time they load. */
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    event.respondWith(fontFirst(req));
    return;
  }
  if (!req.url.startsWith(self.registration.scope)) return;

  const isPage = req.mode === 'navigate' || /\.html$|\/$/.test(url.pathname);
  event.respondWith(isPage ? pageNetworkFirst(req) : cacheFirst(req));
});

async function pageNetworkFirst(req) {
  const cache = await caches.open(CACHE);
  const net = fetch(req).then(r => {
    if (r.ok) cache.put(req, r.clone());
    return r;
  });
  const timeout = new Promise(res => setTimeout(() => res(null), 3000));
  try {
    const r = await Promise.race([net, timeout]);
    if (r) return r;
  } catch (e) {}
  const saved = await caches.match(req, { ignoreSearch: true });
  if (saved) return saved;
  return net.catch(() => caches.match(abs('./')));
}

async function cacheFirst(req) {
  const saved = await caches.match(req, { ignoreSearch: true });
  if (saved) return saved;
  const r = await fetch(req);
  if (r.ok) (await caches.open(CACHE)).put(req, r.clone());
  return r;
}

async function fontFirst(req) {
  const cache = await caches.open(FONT_CACHE);
  const saved = await cache.match(req);
  if (saved) return saved;
  try {
    const r = await fetch(req);
    if (r.ok || r.type === 'opaque') cache.put(req, r.clone());
    return r;
  } catch (e) {
    return new Response('', { status: 504 });
  }
}
