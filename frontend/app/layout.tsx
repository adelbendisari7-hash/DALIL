import type { Metadata, Viewport } from "next";
import { Barlow_Condensed } from "next/font/google";
import "./globals.css";
import TopBar from "@/components/TopBar";
import { cookies } from "next/headers";
import { dirOf, isLang, LANG_COOKIE, setLang, t } from "@/lib/i18n";


// Texte courant : police du système (globals.css), lisible et sans téléchargement ; Barlow Condensed pour les titres.
const display = Barlow_Condensed({ subsets: ["latin"], weight: ["600", "700"], variable: "--font-display", display: "swap" });

export const metadata: Metadata = {
  title: "DALIL",
  description: t("app.tagline"),
  manifest: "/manifest.webmanifest",
  icons: { icon: "/icon.svg", apple: "/apple-touch-icon.png" },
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
