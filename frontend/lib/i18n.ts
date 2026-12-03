import fr from "@/messages/fr.json";
import ar from "@/messages/ar.json";

const catalogs: Record<string, Record<string, string>> = { fr, ar };
export type Lang = "fr" | "ar";

/** Langue choisie : cookie `dalil_lang`, lu par le serveur (layout : lang et dir de la page) et par le navigateur. */
export const LANG_COOKIE = "dalil_lang";
export const isLang = (v: unknown): v is Lang => v === "fr" || v === "ar";

function fromCookie(): Lang {
  if (typeof document === "undefined") return "fr";
  const m = document.cookie.match(/(?:^|;\s*)dalil_lang=(fr|ar)/);
  return m ? (m[1] as Lang) : "fr";
}
let current: Lang = fromCookie();

export function setLang(l: Lang) {
  current = l;
}
export const getLang = (): Lang => current;
export const dirOf = (l: Lang) => (l === "ar" ? "rtl" : "ltr");

/** Change de langue et recharge la page : tous les textes, le sens de lecture et les dates suivent. */
export function chooseLang(l: Lang) {
  document.cookie = `${LANG_COOKIE}=${l}; path=/; max-age=31536000; samesite=lax`;
  window.location.reload();
}

/** Format des nombres et des dates de la langue (chiffres latins aussi en arabe, comme sur les prix en Algérie). */
export const locale = () => (current === "ar" ? "ar-DZ-u-nu-latn" : "fr-FR");

/** Tout texte d'interface passe par ici. Les {variables} sont remplacées ; repli sur le français. */
export function t(key: string, vars?: Record<string, string | number>): string {
  let s = catalogs[current]?.[key] ?? (fr as Record<string, string>)[key] ?? key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, String(v));
  return s;
}

/** Montants et distances avec leur unité dans la langue (« 18 500 DA » ou « 18.500 دج »). */
export const fmtDA = (n: number) => t("unit.da", { n: Math.round(n).toLocaleString(locale()) });
export const fmtKm = (n: number) => t("unit.km", { n: n.toLocaleString(locale()) });
