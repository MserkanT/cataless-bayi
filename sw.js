// CATALESS Konfigüratör — çevrimdışı çalışma.
// Uygulama kabuğu: önce önbellek (anında açılır), arkada yenilenir.
// data/: her zaman önce ağ (güncel fiyat), ağ yoksa son kopya.
const CACHE = "cataless-bayi-v45";
const SHELL = ["data/spek.json", "assets/tds.js", "assets/kilit.js", "assets/opsiyon.js", "assets/genel.js", "assets/talep.js", "assets/talep-kayit.js", "./", "index.html", "manifest.webmanifest", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.hostname.endsWith(".supabase.co")) return; // ortak kayıt: hiç önbelleğe alma, hep canlı veri
  if (url.pathname.includes("/data/")) { const key = "data/" + url.pathname.split("/data/")[1];
    e.respondWith(fetch(req).then(r => { const k = r.clone(); caches.open(CACHE).then(c => c.put(key, k)); return r; })
      .catch(() => caches.match(key)));
    return;
  }
  // Sayfanın kendisi: önce ağ (yeni sürüm hemen gelsin), ağ yoksa kayıtlı kopya
  if (req.mode === "navigate" || url.pathname.endsWith("/") || url.pathname.endsWith("index.html")) {
    e.respondWith(fetch(req, {cache: "no-store"}).then(r => { const k = r.clone(); caches.open(CACHE).then(c => c.put(req, k)); return r; })
      .catch(() => caches.match(req).then(h => h || caches.match("index.html"))));
    return;
  }
  e.respondWith(caches.match(req).then(hit => {
    const net = fetch(req).then(r => { if (r && (r.ok || r.type === "opaque")) { const k = r.clone(); caches.open(CACHE).then(c => c.put(req, k)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
