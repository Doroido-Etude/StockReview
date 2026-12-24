// 配当株レビュー帳：オフラインでも開けるようにするための仕組み
// 画面のファイルは「ネット優先、つながらなければ保存しておいたもの」、外部の部品（Firebase・フォント）は「保存しておいたもの優先」
const CACHE = "haitou-v79";
const SHELL = ["./", "index.html", "guide.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "metrics.js", "fs.html", "learn.html", "learn-data.js", "learn-content.js", "learn-mock.js"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  if (/googleapis\.com$/.test(u.hostname) && !/fonts\.googleapis\.com/.test(u.hostname)) return;   // データのやり取りは触らない
  if (u.origin === location.origin){
    e.respondWith(fetch(e.request.url, {cache:"no-cache", credentials:"same-origin"}).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); return r; }).catch(() => caches.match(e.request, {ignoreSearch:true})));
    return; }
  if (/gstatic\.com|fonts\.googleapis\.com|cdnjs\.cloudflare\.com/.test(u.hostname)){
    e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); return r; })));
  }
});
