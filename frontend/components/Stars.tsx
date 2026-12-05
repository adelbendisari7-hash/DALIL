"use client";
// Notes en étoiles (05/12/2026) : affichage d'une moyenne, et saisie de 1 à 5 étoiles (groupe de boutons radio,
// lisible au lecteur d'écran et utilisable au doigt : cibles de 44 px).
import { t } from "@/lib/i18n";

const fmt = (n: number) => n.toFixed(1).replace(".", ",");

/** « ★★★★☆ 4,3 (12) » : moyenne arrondie à la demi-étoile pour le dessin, valeur exacte écrite à côté. */
export function StarsShow({ avg, count, small }: { avg: number; count?: number; small?: boolean }) {
  const filled = Math.round(avg * 2) / 2;
  return (
    <span className={`stars${small ? " stars-small" : ""}`} aria-label={t("rating.aria", { avg: fmt(avg), count: count ?? 0 })}>
      <span className="stars-row" aria-hidden>
        {[1, 2, 3, 4, 5].map((i) => <span key={i} className={i <= filled ? "is-on" : i - 0.5 === filled ? "is-half" : ""}>★</span>)}
      </span>
      <span aria-hidden><strong>{fmt(avg)}</strong>{count != null && <span className="meta"> ({count})</span>}</span>
    </span>
  );
}

/** Choix de 1 à 5 étoiles ; `optional` ajoute « Sans avis » (accueil du vendeur). */
export function StarsInput({ name, value, onChange, legend, optional }: {
  name: string; value: number | null; onChange: (v: number | null) => void; legend: string; optional?: boolean;
}) {
  return (
    <fieldset className="stars-input">
      <legend>{legend}</legend>
      <div className="stars-choices">
        {[1, 2, 3, 4, 5].map((i) => (
          <label key={i} className={value != null && i <= value ? "is-on" : ""}>
            <input type="radio" name={name} value={i} checked={value === i} onChange={() => onChange(i)} />
            <span aria-hidden>★</span>
            <span className="sr-only">{t("rating.stars", { n: i })}</span>
          </label>
        ))}
        {optional && value != null && (
          <button type="button" className="link-btn" onClick={() => onChange(null)}>{t("rating.clear")}</button>
        )}
      </div>
    </fieldset>
  );
}
