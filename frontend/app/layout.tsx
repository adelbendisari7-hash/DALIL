import type { Metadata, Viewport } from "next";
import { Barlow_Condensed } from "next/font/google";
import "./globals.css";
import TopBar from "@/components/TopBar";
import { cookies } from "next/headers";
import { dirOf, isLang, LANG_COOKIE, setLang, t } from "@/lib/i18n";


// Texte courant : police du système (globals.css), lisible et sans téléchargement ; Barlow Condensed pour les titres.
const display = Barlow_Condensed({ subsets: ["latin"], weight: ["600", "700"], variable: "--font-display", display: "swap" });

// Adresse publique du site (aperçus de liens) : NEXT_PUBLIC_SITE_URL, sinon celle de Vercel, sinon le poste local
const SITE = process.env.NEXT_PUBLIC_SITE_URL
  || (process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : "http://localhost:3000");

// Logo partout : onglet (SVG, .ico pour les anciens navigateurs), écran d'accueil du téléphone, aperçu des liens
// partagés (WhatsApp, Facebook, Messenger, SMS). Images produites par `node scripts/icones.mjs`.
export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: { default: "DALIL", template: "%s · DALIL" },
  description: t("app.tagline"),
  applicationName: "DALIL",
  manifest: "/manifest.webmanifest",
  icons: {
    icon: [{ url: "/favicon.ico", sizes: "48x48" }, { url: "/icon.svg", type: "image/svg+xml" }],
    apple: "/apple-touch-icon.png",
  },
  appleWebApp: { capable: true, title: "DALIL", statusBarStyle: "black-translucent" },
  openGraph: {
    type: "website", siteName: "DALIL", title: "DALIL : diagnostic auto et pièces détachées en Algérie",
    description: t("app.tagline"), locale: "fr_DZ", alternateLocale: ["ar_DZ"],
    images: [{ url: "/og.png", width: 1200, height: 630, alt: "DALIL دليل" }],
  },
  twitter: { card: "summary_large_image", title: "DALIL", description: t("app.tagline"), images: ["/og.png"] },
};

export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: "#152a42", viewportFit: "cover" };

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  // Langue du cookie : le rendu du serveur sort déjà dans la bonne langue et le bon sens de lecture
  const c = (await cookies()).get(LANG_COOKIE)?.value;
  const lang = isLang(c) ? c : "fr";
  setLang(lang);
  return (
    <html lang={lang} dir={dirOf(lang)} className={display.variable}>
      <body>
        <TopBar />
        <main>{children}</main>
      </body>
    </html>
  );
}
