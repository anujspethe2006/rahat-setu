const CACHE = "rahat-setu-pwa-v2.2";
const ASSETS = ["/pwa/manifest.webmanifest"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || e.request.url.includes("/v2/")) return;

  const isNav = e.request.mode === "navigate" || e.request.url.endsWith("/pwa/") || e.request.url.endsWith("/index.html");
  if (isNav) {
    // Network-first for HTML so new Vite builds never serve stale hashed script tags
    e.respondWith(
      fetch(e.request)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put("/pwa/index.html", copy));
          return res;
        })
        .catch(() => caches.match("/pwa/index.html"))
    );
    return;
  }

  e.respondWith(
    caches.match(e.request).then(
      (cached) =>
        cached ||
        fetch(e.request).then((res) => {
          if (res.ok && e.request.url.includes("/pwa/assets/")) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy));
          }
          return res;
        })
    )
  );
});
