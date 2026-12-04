"use client";
import { useEffect, useState } from "react";
import { t } from "@/lib/i18n";

/** Événement d'installation de Chrome et Edge (Android, ordinateur) : absent des types du DOM. */
type InstallPrompt = Event & { prompt: () => Promise<void>; userChoice: Promise<{ outcome: "accepted" | "dismissed" }> };

const LATER = "dalil-install-later";

/** Déjà ouvert comme une application (écran d'accueil, ou application DALIL des stores) : rien à proposer. */
function installed(): boolean {
  return /DALIL-App/.test(navigator.userAgent)
    || window.matchMedia("(display-mode: standalone)").matches
    || (navigator as Navigator & { standalone?: boolean }).standalone === true;
}

/** iPhone et iPad (l'iPad récent se dit « Mac » mais a un écran tactile) : pas de bouton, seulement le menu Partager. */
function isIos(): boolean {
  return /iphone|ipad|ipod/i.test(navigator.userAgent)
    || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
}

/**
 * « Installer DALIL » : bouton sur Android (invite du navigateur), marche à suivre sur iPhone.
 * Caché une fois installé ; sur l'accueil, « Plus tard » le cache pour de bon ; dans le compte, il reste.
 */
export default function InstallApp({ place = "home" }: { place?: "home" | "account" }) {
  const [prompt, setPrompt] = useState<InstallPrompt | null>(null);
  const [ios, setIos] = useState(false);
  const [hidden, setHidden] = useState(true);

  useEffect(() => {
    if (installed()) return;
    if (place === "home" && localStorage.getItem(LATER)) return;
    setHidden(false);
    setIos(isIos());
    const onPrompt = (e: Event) => { e.preventDefault(); setPrompt(e as InstallPrompt); };
    const onInstalled = () => { setPrompt(null); setHidden(true); };
    window.addEventListener("beforeinstallprompt", onPrompt);
    window.addEventListener("appinstalled", onInstalled);
    return () => {
      window.removeEventListener("beforeinstallprompt", onPrompt);
      window.removeEventListener("appinstalled", onInstalled);
    };
  }, [place]);

  // Rien à montrer tant que le navigateur ne propose pas l'installation (http, Firefox, déjà installé), sauf sur iPhone.
  if (hidden || (!prompt && !ios)) return null;

  const install = async () => {
    if (!prompt) return;
    await prompt.prompt();
    const { outcome } = await prompt.userChoice;
    setPrompt(null);
    if (outcome === "accepted") setHidden(true);
  };
  const later = () => { localStorage.setItem(LATER, "1"); setHidden(true); };

  return (
    <div className="card install-app" role="region" aria-label={t("install.title")}>
      <h2 className="card-title">{t("install.title")}</h2>
      {prompt ? (
        <p className="help">{t("install.help")}</p>
      ) : (
        <p className="help install-ios">
          {/* Icône Partager de Safari : un carré ouvert et une flèche vers le haut */}
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2"
            strokeLinecap="round" strokeLinejoin="round" aria-hidden>
            <path d="M8 9H6v11h12V9h-2M12 3v12M8.5 6.5 12 3l3.5 3.5" />
          </svg>
          {t("install.ios")}
        </p>
      )}
      <div className="actions">
        {prompt && <button type="button" className="btn btn-primary" onClick={install}>{t("install.button")}</button>}
        {place === "home" && <button type="button" className="btn btn-ghost" onClick={later}>{t("install.later")}</button>}
      </div>
    </div>
  );
}
