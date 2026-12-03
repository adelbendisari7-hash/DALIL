import { t } from "@/lib/i18n";

// Symbole DALIL (public/logo-symbole.svg) dessiné en ligne, pour pouvoir animer l'écrou : repère de carte, anneau
// jaune et cœur hexagonal. Pendant un chargement, l'écrou tourne d'un sixième de tour puis marque un temps, comme
// une clé qui serre : l'hexagone retombe sur lui-même, sans saut.
const OUTER = "M0 -100 L86.6 -50 L86.6 50 L0 136.6 L-86.6 50 L-86.6 -50 Z";
const RING = "M0 -60 L51.96 -30 L51.96 30 L0 60 L-51.96 30 L-51.96 -30 Z";
const CORE = "M0 -34 L29.44 -17 L29.44 17 L0 34 L-29.44 17 L-29.44 -17 Z";

export function LogoMark({ spinning = false, tone = "color", className = "" }: {
  spinning?: boolean; tone?: "color" | "white"; className?: string;
}) {
  const outer = tone === "white" ? "#FFFFFF" : "var(--logo-pin, #1F3B5C)";
  const core = tone === "white" ? "var(--logo-core, #1F3B5C)" : "var(--logo-pin, #1F3B5C)";
  return (
    <svg className={`logo-mark${spinning ? " is-spinning" : ""} ${className}`} viewBox="-90.6 -104 181.21 244.6"
      aria-hidden focusable="false">
      <path d={OUTER} fill={outer} />
      <g className="logo-nut">
        <path d={RING} fill="#F2B705" />
        <path d={CORE} fill={core} />
      </g>
    </svg>
  );
}

/** Chargement d'une page ou d'un panneau : le logo dont l'écrou tourne, et le texte pour les lecteurs d'écran.
 * Il n'apparaît qu'après un court instant : un chargement rapide ne fait pas clignoter l'écran. */
export default function Loading({ label, size = "md" }: { label?: string; size?: "md" | "lg" }) {
  return (
    <div className={`loading loading-${size}`} role="status" aria-live="polite">
      <LogoMark spinning />
      <span className="loading-label">{label ?? t("common.loading")}</span>
    </div>
  );
}
