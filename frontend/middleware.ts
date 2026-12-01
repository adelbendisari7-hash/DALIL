import { NextResponse, type NextRequest } from "next/server";

/** Hébergement d'essai (site sur Vercel, API sur Hugging Face) : chaque appel relayé vers l'API porte l'adresse du
 * client et une clé partagée (DALIL_PROXY_SECRET). L'API ne croit l'adresse qu'avec la bonne clé
 * (backend/app/security.py, client_ip) : limites d'essais et décomptes « une fois par client » restent justes.
 * Sans DALIL_PROXY_SECRET (portable, tests), rien ne change. */
export const config = { matcher: "/api/v1/:path*" };

export function middleware(req: NextRequest) {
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
