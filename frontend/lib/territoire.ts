"use client";
// Tout le territoire (05/12/2026) : 69 wilayas et leurs communes. La carte et les listes s'ouvrent sur la wilaya de
// l'utilisateur : celle choisie sur ce téléphone (« Changer »), sinon celle de son compte, sinon toute l'Algérie.
import { useEffect, useState } from "react";
import { api, session } from "@/lib/api";
import { getLang } from "@/lib/i18n";

export type Wilaya = { code: string; nom_fr: string; nom_ar: string | null; lat: number; lng: number; bbox: [number, number, number, number] | null };
export type Commune = { id: number; code: string; wilaya_code: string; nom_fr: string; nom_ar: string | null; lat: number | null; lng: number | null };
/** Commune et wilaya d'un compte (GET /auth/me, champ `place`). */
export type Place = {
  commune_id: number; commune: string; commune_ar: string | null; lat: number | null; lng: number | null;
  wilaya_code: string; wilaya: string | null; wilaya_ar: string | null; bbox: [number, number, number, number] | null;
};
/** Où ouvrir une carte : un point et un zoom, ou le cadre d'une wilaya (sud, ouest, nord, est). */
export type MapStart = { center: [number, number]; zoom: number } | { bbox: [number, number, number, number] };

export const ALGERIA: MapStart = { center: [28.2, 2.6], zoom: 5 };
const KEY = "dalil.wilaya";
const EVENT = "dalil-wilaya";

let wilayasCache: Promise<Wilaya[]> | null = null;
const communesCache = new Map<string, Promise<Commune[]>>();

export function loadWilayas(): Promise<Wilaya[]> {
  wilayasCache ??= api<Wilaya[]>("/geo/wilayas").catch((e) => { wilayasCache = null; throw e; });
  return wilayasCache;
}
export function loadCommunes(wilaya: string): Promise<Commune[]> {
  let p = communesCache.get(wilaya);
  if (!p) {
    p = api<Commune[]>(`/geo/communes?wilaya=${wilaya}`).catch((e) => { communesCache.delete(wilaya); throw e; });
    communesCache.set(wilaya, p);
  }
  return p;
}

/** Nom dans la langue de l'interface (le français si l'arabe manque). */
export const placeName = (fr: string | null | undefined, ar: string | null | undefined) =>
  (getLang() === "ar" && ar ? ar : fr) ?? "";

export function chosenWilaya(): string | null {
  try { return localStorage.getItem(KEY); } catch { return null; }
}
export function chooseWilaya(code: string | null): void {
  try {
    if (code) localStorage.setItem(KEY, code); else localStorage.removeItem(KEY);
  } catch { /* stockage indisponible : le choix vaut pour cette page */ }
  window.dispatchEvent(new Event(EVENT));
}

/** Wilaya à montrer : choisie sur ce téléphone, sinon celle du compte. */
export function myWilaya(): string | null {
  return chosenWilaya() ?? (session.user()?.place?.wilaya_code ?? null);
}

/** Wilaya à montrer, mise à jour quand l'utilisateur se connecte ou change de wilaya. */
export function useMyWilaya(): string | null {
  const [code, setCode] = useState<string | null>(null);
  useEffect(() => {
    const read = () => setCode(myWilaya());
    read();
    window.addEventListener(EVENT, read);
    window.addEventListener("dalil-auth", read);
    return () => { window.removeEventListener(EVENT, read); window.removeEventListener("dalil-auth", read); };
  }, []);
  return code;
}

/** Point de départ d'une carte : la commune du compte (si la wilaya montrée est la sienne), sinon le cadre de la
 * wilaya montrée, sinon toute l'Algérie. */
export function useMapStart(): MapStart | null {
  const code = useMyWilaya();
  const [start, setStart] = useState<MapStart | null>(null);
  useEffect(() => {
    let stop = false;
    const place = session.user()?.place;
    if (place && (!code || code === place.wilaya_code) && place.lat != null && place.lng != null) {
      setStart({ center: [place.lat, place.lng], zoom: 12 });
      return;
    }
    if (!code) { setStart(ALGERIA); return; }
    loadWilayas()
      .then((ws) => {
        const w = ws.find((x) => x.code === code);
        if (!stop) setStart(w?.bbox ? { bbox: w.bbox } : w ? { center: [w.lat, w.lng], zoom: 9 } : ALGERIA);
      })
      .catch(() => { if (!stop) setStart(ALGERIA); });
    return () => { stop = true; };
  }, [code]);
  return start;
}

/** Place une carte Leaflet à son point de départ. */
export function applyStart(map: import("leaflet").Map, start: MapStart): void {
  if ("bbox" in start) {
    const [s, w, n, e] = start.bbox;
    map.fitBounds([[s, w], [n, e]], { padding: [10, 10] });
  } else map.setView(start.center, start.zoom);
}
