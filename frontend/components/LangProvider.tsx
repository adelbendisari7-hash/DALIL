"use client";
import { LangContext, setLang, type Lang } from "@/lib/i18n";

/** Donne la langue de la page aux textes écrits par le serveur (voir lib/i18n.ts). */
export default function LangProvider({ lang, children }: { lang: Lang; children: React.ReactNode }) {
  if (typeof document !== "undefined") setLang(lang);
  return LangContext ? <LangContext.Provider value={lang}>{children}</LangContext.Provider> : <>{children}</>;
}
