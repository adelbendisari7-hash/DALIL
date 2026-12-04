import { NextResponse, type NextRequest } from "next/server";

/** Deux rôles :
 * 1. Relais vers l'API (/api/v1/...) — hébergement d'essai (site sur Vercel, API sur Hugging Face) : chaque appel
 *    relayé porte l'adresse du client et une clé partagée (DALIL_PROXY_SECRET). L'API ne croit l'adresse qu'avec la
 *    bonne clé (backend/app/security.py, client_ip). Sans DALIL_PROXY_SECRET (portable, tests), rien ne change.
 * 2. Pages — politique de sécurité du contenu (CSP) avec un nonce tiré au hasard à chaque page (sécurité,
 *    04/12/2026, docs/securite.md) : seuls les scripts de Next.js, qui portent ce nonce, s'exécutent. Un script
 *    injecté dans une page (XSS) n'a pas le nonce et reste lettre morte. Next.js pose le nonce lui-même : il le lit
 *    dans l'en-tête Content-Security-Policy de la requête. */
export const config = {
  matcher: [
    "/api/v1/:path*",
    // Pages seulement : ni fichiers statiques (avec un point), ni préchargements de Next.js
    { source: "/((?!_next/static|_next/image|api/).*)", missing: [{ type: "header", key: "next-router-prefetch" }] },
  ],
};

const DEV = process.env.NODE_ENV !== "production";
const API_ORIGIN = (() => {
  try { return process.env.NEXT_PUBLIC_API_URL ? new URL(process.env.NEXT_PUBLIC_API_URL).origin : ""; } catch { return ""; }
})();

export function csp(nonce: string): string {
  return [
    "default-src 'self'",
    // 'strict-dynamic' : un script autorisé (avec le nonce) peut charger les morceaux de Next.js ; rien d'autre
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${DEV ? " 'unsafe-eval'" : ""}`,
    "style-src 'self' 'unsafe-inline'",   // styles posés par React et par la carte Leaflet (pas de script)
    `img-src 'self' data: blob: https://tile.openstreetmap.org ${API_ORIGIN}`.trim(),
    "font-src 'self' data:",
    `connect-src 'self' ${API_ORIGIN}${DEV ? " ws: wss:" : ""}`.trim(),
    "media-src 'self' blob:",
    "worker-src 'self'",
    "manifest-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join("; ");
}

function proxy(req: NextRequest) {
  const secret = process.env.DALIL_PROXY_SECRET;
  if (!secret) return NextResponse.next();
  const headers = new Headers(req.headers);
  headers.delete("x-dalil-client");      // jamais la valeur envoyée par le navigateur
  headers.delete("x-dalil-proxy-key");
  // Sur Vercel, x-real-ip et x-forwarded-for sont écrits par Vercel (adresse du visiteur)
  const ip = req.headers.get("x-real-ip") || (req.headers.get("x-forwarded-for") || "").split(",")[0].trim();
  if (ip) headers.set("x-dalil-client", ip);
  headers.set("x-dalil-proxy-key", secret);
  return NextResponse.next({ request: { headers } });
}

export function middleware(req: NextRequest) {
  if (req.nextUrl.pathname.startsWith("/api/")) return proxy(req);
  const nonce = btoa(crypto.randomUUID());
  const policy = csp(nonce);
  const headers = new Headers(req.headers);
  headers.set("x-nonce", nonce);
  headers.set("Content-Security-Policy", policy);
  const res = NextResponse.next({ request: { headers } });
  res.headers.set("Content-Security-Policy", policy);
  return res;
}
