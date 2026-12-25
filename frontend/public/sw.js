// Service worker DALIL : application installable (F15) et listes consultables hors ligne.
const SHELL = "dalil-shell-v6";
// v2 (04/12/2026, sécurité) : l'ancien cache pouvait garder des listes d'un compte (/me/vehicles...) ; il est effacé.
const DATA = "dalil-data-v2";
// Pages utiles sans réseau, gardées avec leurs scripts dès l'installation (sans leurs scripts, elles planteraient).
const PAGES = ["/", "/pieces", "/panne", "/magasins", "/garages", "/demandes", "/occasion"];
const SHELL_URLS = ["/manifest.webmanifest", "/icon.svg", "/logo-symbole-blanc.svg", "/logo-symbole.svg"];
// Listes de référence gardées pour la consultation hors ligne après un premier chargement.
const CACHEABLE_API = ["/vehicles/", "/parts/categories", "/shops/recommend", "/shops?", "/geo/communes", "/geo/wilayas"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(SHELL).then(async (c) => {
    await c.addAll(SHELL_URLS);
    // Une page ou un script qui manque n'empêche pas l'installation : il sera gardé à la première visite
    const files = new Set();
    await Promise.allSettled(PAGES.map(async (page) => {
      const res = await fetch(page);
      if (!res.ok) return;
      await c.put(page, res.clone());
      for (const m of (await res.text()).matchAll(/\/_next\/static\/[\w\-./%()[\]]+?\.(?:js|css|woff2)/g)) files.add(m[0]);
    }));
    await Promise.allSettled([...files].map((f) => c.add(f)));
    return self.skipWaiting();
  }));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => ![SHELL, DATA].includes(k)).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

/** Sans réseau : la copie gardée. La page d'accueil ne remplace qu'une page (jamais une réponse de l'API ni un script :
 * l'application recevrait du HTML à la place d'une liste et planterait). */
async function fromCache(req) {
  const hit = await caches.match(req);
  if (hit) return hit;
  if (req.mode !== "navigate") return Response.error();
  return (await caches.match(req, { ignoreSearch: true })) || (await caches.match("/")) || Response.error();
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // Morceaux de page demandés par Next à chaque lien : pas gardés. Sans réseau, Next ouvre alors la page entière.
  if (url.searchParams.has("_rsc")) return;
  const isApi = url.pathname.includes("/api/v1/");
  // Jamais en cache ce qui appartient à un compte (téléphone partagé, appareil perdu) : requête connectée, /me/, /auth/
  const personal = req.headers.has("Authorization") || /\/api\/v1\/(me|auth|admin|part-requests|diagnosis)(\/|$)/.test(url.pathname);
  if (isApi && (personal || !CACHEABLE_API.some((p) => (url.pathname + url.search).includes(p)))) return;
  // Réseau d'abord, cache en secours : les données restent fraîches quand le réseau répond.
  e.respondWith(
    fetch(req)
      .then((res) => {
        const noStore = (res.headers.get("Cache-Control") || "").includes("no-store");
        if (res.ok && !noStore && (isApi || url.origin === self.location.origin)) {
          const copy = res.clone();
          caches.open(isApi ? DATA : SHELL).then((c) => c.put(req, copy));
        }
        return res;
      })
      .catch(() => fromCache(req))
  );
});

// Notifications envoyées par DALIL (Web Push) : affichées même application fermée ; un toucher ouvre la bonne page.
self.addEventListener("push", (e) => {
  let msg = {};
  try {
    msg = e.data ? e.data.json() : {};
  } catch {
    msg = { title: "DALIL", body: e.data ? e.data.text() : "" };
  }
  e.waitUntil(self.registration.showNotification(msg.title || "DALIL", {
    body: msg.body || "", tag: msg.tag || undefined, icon: "/icon-192.png", badge: "/badge-96.png",
    data: { url: msg.url || "/" },
  }));
});

self.addEventListener("notificationclick", (e) => {
  e.notification.close();
  // Seulement une page de DALIL : jamais un autre site, même si le message en nommait un
  const target = new URL((e.notification.data && e.notification.data.url) || "/", self.location.origin);
  const url = target.origin === self.location.origin ? target.href : self.location.origin + "/";
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((wins) => {
    const same = wins.find((w) => w.url.startsWith(self.location.origin));
    if (same) return same.navigate(url).then((w) => (w || same).focus());
    return self.clients.openWindow(url);
  }));
});
