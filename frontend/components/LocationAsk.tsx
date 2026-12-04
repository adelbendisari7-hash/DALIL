"use client";
// Au-dessus des listes (magasins, mécaniciens, dépanneurs) : la première fois, une carte explique pourquoi DALIL
// demande la position, puis « Autoriser » déclenche la demande du téléphone. Ensuite, une ligne discrète dit que la
// liste est classée du plus près au plus loin. Refus : comment réactiver, et la liste s'affiche quand même.
import type { GeoState } from "@/lib/position";
import { t } from "@/lib/i18n";

export default function LocationAsk({ state, onAllow, what }: { state: GeoState; onAllow: () => void; what: string }) {
  if (state === "checking") return null;
  if (state === "ok") {
    return (
      <p className="geo-line" role="status">
        <span className="geo-dot" aria-hidden />{t("geo.sorted")}{" "}
        <button type="button" className="link-btn" onClick={onAllow}>{t("geo.refresh")}</button>
      </p>
    );
  }
  if (state === "busy") return <p className="geo-line" role="status"><span className="geo-dot is-busy" aria-hidden />{t("geo.busy")}</p>;
  if (state === "insecure") return <p className="help">{t("geo.insecure")}</p>;
  if (state === "unavailable") {
    return (
      <p className="help">{t("geo.unavailable")} <button type="button" className="link-btn" onClick={onAllow}>{t("geo.retry")}</button></p>
    );
  }
  if (state === "denied") return <p className="help" role="status">{t("geo.denied")}</p>;
  return (
    <div className="card geo-ask">
      <h2 className="card-title">{t("geo.ask.title")}</h2>
      <p className="help">{t("geo.ask.text", { what })}</p>
      <button type="button" className="btn btn-primary" onClick={onAllow}>{t("geo.allow")}</button>
      <p className="help geo-private">{t("geo.private")}</p>
    </div>
  );
}
