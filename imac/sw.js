/* 실·시간 아이맥 — 인터넷이 되면 늘 새 파일을 받고, 잠깐 끊기면 마지막으로 받아 둔 화면으로 엶 (범위: imac/ 폴더만) */
const CACHE = 'silsigan-imac-v1';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./']).catch(() => {}))); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (url.pathname.endsWith('version.json')) return;   // 버전 확인은 늘 인터넷으로만
  const page = e.request.mode === 'navigate';
  e.respondWith(fetch(e.request, {cache: 'no-cache'}).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(page ? './' : e.request, copy)); }
    return r;
  }).catch(() => caches.match(page ? './' : e.request).then(r => r || caches.match('./'))));
});
