"use client";
// Position de l'utilisateur, lue automatiquement pour classer magasins, mécaniciens et dépanneurs du plus près au
// plus loin (04/12/2026). Le navigateur demande l'autorisation une seule fois ; avant cette demande, DALIL explique
// pourquoi (carte « Autoriser la localisation », components/LocationAsk.tsx). Une fois accordée, la position est relue
// à chaque liste, sans rien demander. La position reste sur le téléphone, sauf pour chercher les lieux proches.
import { useCallback, useEffect, useState } from "react";

export type GeoState = "checking" | "ask" | "busy" | "ok" | "denied" | "unavailable" | "insecure";
const OK_KEY = "dalil_geo_ok";          // autorisation déjà accordée (navigateurs sans l'API des permissions)
const LATER_KEY = "dalil_geo_later";    // « Pas maintenant » sur la carte de l'accueil

export function directionsUrl(lat: number, lng: number): string {
  // Ouvre l'application Google Maps en itinéraire depuis la position du téléphone (le site s'il n'y a pas l'application)
  return `https://www.google.com/maps/dir/?api=1&destination=${lat.toFixed(6)},${lng.toFixed(6)}&travelmode=driving`;
}

/** Distance à vol d'oiseau, en kilomètres. */
export function distanceKm(a: [number, number], b: [number, number]): number {
  const rad = Math.PI / 180;
  const h = Math.sin(((b[0] - a[0]) * rad) / 2) ** 2
    + Math.cos(a[0] * rad) * Math.cos(b[0] * rad) * Math.sin(((b[1] - a[1]) * rad) / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
}

export function laterOnHome(): boolean {
  try { return localStorage.getItem(LATER_KEY) === "1"; } catch { return false; }
}
export function setLaterOnHome(): void {
  try { localStorage.setItem(LATER_KEY, "1"); } catch { /* stockage indisponible */ }
}

async function permission(): Promise<"granted" | "denied" | "prompt" | "unknown"> {
  try {
    const p = await navigator.permissions?.query({ name: "geolocation" as PermissionName });
    return p ? (p.state as "granted" | "denied" | "prompt") : "unknown";
  } catch {
    return "unknown";
  }
}

/** `auto` : lire la position tout de suite si l'autorisation est déjà accordée (sinon, attendre « Autoriser »). */
export function useMyPosition(auto = true) {
  const [pos, setPos] = useState<[number, number] | null>(null);
  const [state, setState] = useState<GeoState>("checking");

  const locate = useCallback(() => {
    if (!navigator.geolocation) return setState("unavailable");
    setState("busy");
    navigator.geolocation.getCurrentPosition(
      (p) => {
        setPos([p.coords.latitude, p.coords.longitude]);
        setState("ok");
        try { localStorage.setItem(OK_KEY, "1"); } catch { /* stockage indisponible */ }
      },
      (e) => {
        if (e.code === e.PERMISSION_DENIED) {
          try { localStorage.removeItem(OK_KEY); } catch { /* stockage indisponible */ }
          setState("denied");
        } else setState("unavailable");
      },
      // Position récente acceptée (une minute) : l'utilisateur a pu bouger, mais pas de longue attente du GPS
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 },
    );
  }, []);

  useEffect(() => {
    let stop = false;
    (async () => {
      if (!window.isSecureContext) return setState("insecure");
      if (!navigator.geolocation) return setState("unavailable");
      const p = await permission();
      if (stop) return;
      let known = false;
      try { known = localStorage.getItem(OK_KEY) === "1"; } catch { /* stockage indisponible */ }
      if (p === "granted" || (p === "unknown" && known)) {
        if (auto) locate(); else setState("ok");    // déjà autorisée : rien à demander
      } else setState(p === "denied" ? "denied" : "ask");
    })();
    return () => { stop = true; };
  }, [auto, locate]);

  return { pos, state, locate };
}
