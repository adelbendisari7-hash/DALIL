/** @type {import('next').NextConfig} */
// L'API est jointe par le serveur du site (même adresse que le site) : un téléphone sur le même Wi-Fi n'a
// qu'une adresse à connaître, et le navigateur n'a pas besoin d'autorisation CORS.
const API_INTERNAL = process.env.DALIL_API_INTERNAL || "http://127.0.0.1:8000";

// En-têtes de sécurité de toutes les pages (sécurité, 04/12/2026, docs/securite.md). La politique CSP n'autorise
// que DALIL lui-même, les tuiles de la carte OpenStreetMap et, si l'API est ailleurs, son adresse : un script injecté
// ne pourrait ni se charger d'ailleurs ni envoyer le jeton de connexion à un autre site.
// 'unsafe-inline' pour les scripts : Next.js écrit ses propres scripts dans la page ; 'unsafe-eval' seulement en
// développement (rechargement à chaud).
const DEV = process.env.NODE_ENV !== "production";
const API_ORIGIN = (() => {
  try { return process.env.NEXT_PUBLIC_API_URL ? new URL(process.env.NEXT_PUBLIC_API_URL).origin : ""; } catch { return ""; }
})();
const CSP = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${DEV ? " 'unsafe-eval'" : ""}`,
  "style-src 'self' 'unsafe-inline'",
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
const SECURITY_HEADERS = [
  { key: "Content-Security-Policy", value: CSP },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  // Ignoré en http (réseau local) ; en https, le navigateur refuse ensuite toute version non chiffrée du site
  { key: "Strict-Transport-Security", value: "max-age=31536000; includeSubDomains" },
  // Micro (dictée, bruit du moteur), position (magasins proches), appareil photo (pièces) : pour DALIL seulement
  { key: "Permissions-Policy", value: "camera=(self), microphone=(self), geolocation=(self), interest-cohort=()" },
  { key: "Cross-Origin-Opener-Policy", value: "same-origin" },
];

const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,   // ne pas annoncer « Next.js » (version et outil) à un attaquant
  async headers() {
    return [
      { source: "/:path*", headers: SECURITY_HEADERS },
      // Le service worker n'est jamais gardé en cache : une correction de sécurité arrive au prochain chargement
      { source: "/sw.js", headers: [{ key: "Cache-Control", value: "no-cache" }] },
    ];
  },
  output: "standalone",
  distDir: process.env.NEXT_DIST_DIR || ".next",  // .next-e2e pour les tests (playwright.config.ts)
  // Le relais vers l'API abandonne par défaut au bout de 30 s : trop court si l'API vient de démarrer et charge encore
  // ses modèles, ou avec le modèle de langage activé (USE_LLM=1).
  experimental: { proxyTimeout: 120_000 },
  // Mode développement ouvert depuis un téléphone du même Wi-Fi (adresses de réseau local).
  allowedDevOrigins: ["192.168.*.*", "10.*.*.*", "172.*.*.*"],
  // Le lanceur sert le site en mode développement : sans ceci, le badge « N » de Next.js recouvre des boutons sur
  // un téléphone de 360 px (vérification du 19/11/2026, docs/test-telephone.md).
  devIndicators: false,
  async rewrites() {
    return [{ source: "/api/v1/:path*", destination: `${API_INTERNAL}/api/v1/:path*` }];
  },
};
export default nextConfig;
