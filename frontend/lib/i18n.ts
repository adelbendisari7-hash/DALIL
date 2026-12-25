import * as React from "react";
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

/** Rendu sur le serveur : la langue de la page vient de ce contexte (LangProvider, layout), pas d'une variable partagée
 * par tous les visiteurs. Sans lui, le serveur écrivait en français et le navigateur refaisait toute la page en arabe
 * (erreur React 418). Absent des composants purement serveur, qui n'ont pas de contexte. */
const makeContext = (React as unknown as Record<string, unknown>)["createContext"] as typeof React.createContext | undefined;
export const LangContext = makeContext ? makeContext<Lang | null>(null) : null;

export function getLang(): Lang {
  if (typeof document !== "undefined" || !LangContext) return current;
  try {
    return React.use(LangContext) ?? current;
  } catch {   // appelé hors du rendu
    return current;
  }
}
export const dirOf = (l: Lang) => (l === "ar" ? "rtl" : "ltr");

/** Change de langue et recharge la page : tous les textes, le sens de lecture et les dates suivent. */
export function chooseLang(l: Lang) {
  document.cookie = `${LANG_COOKIE}=${l}; path=/; max-age=31536000; samesite=lax`;
  window.location.reload();
}

/** Format des nombres et des dates de la langue (chiffres latins aussi en arabe, comme sur les prix en Algérie). */
export const locale = () => (getLang() === "ar" ? "ar-DZ-u-nu-latn" : "fr-FR");

/** Tout texte d'interface passe par ici. Les {variables} sont remplacées ; repli sur le français. */
export const t = (key: string, vars?: Record<string, string | number>): string => tIn(getLang(), key, vars);

/** Même chose dans une langue donnée (titres des pages, rendus par le serveur). `{n:avis lu|avis lus}` : singulier ou
 * pluriel selon `n` (en français, 0 et 1 sont au singulier). */
export function tIn(lang: Lang, key: string, vars?: Record<string, string | number>): string {
  let s = catalogs[lang]?.[key] ?? (fr as Record<string, string>)[key] ?? key;
  if (vars) s = s.replace(/\{(\w+):([^|{}]*)\|([^{}]*)\}/g, (_, k, one, many) => (Math.abs(Number(vars[k])) < 2 ? one : many));
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, String(v));
  // Français : le signe double reste avec le mot qui le précède (jamais « : » en début de ligne)
  return lang === "fr" ? s.replace(/ (?=[:;?!»%])/g, "\u00a0").replace(/« /g, "«\u00a0") : s;
}

/** Montants et distances avec leur unité dans la langue (« 18 500 DA » ou « 18.500 دج »). */
export const fmtDA = (n: number) => t("unit.da", { n: Math.round(n).toLocaleString(locale()) });
export const fmtKm = (n: number) => t("unit.km", { n: n.toLocaleString(locale()) });

/** Élément d'une ligne assemblée (« commune · repère · horaires ») : isolé en arabe, pour que les morceaux en lettres
 * latines ne changent pas de place. */
export const iso = (s: unknown): string => (getLang() === "ar" ? `\u2068${s}\u2069` : String(s));
