"use client";
import { t } from "@/lib/i18n";

/** Voyants courants du tableau de bord, dessinés pour DALIL (simplifiés, d'après les symboles usuels).
 * Les voyants touchés partent au diagnostic comme une information à part (`warning_lights`, 03/12/2026) : le serveur
 * en tire les pannes types probables et le conseil de sûreté (data/seed/warning_lights.json). Pour trois voyants,
 * « clignote » change le diagnostic : on le demande. Les voyants « stop » affichent tout de suite le conseil de sûreté. */
export type LightState = "fixe" | "clignote";
export type LitLight = { id: string; state: LightState };
export type Light = {
  id: string; color: "red" | "orange"; stop: boolean; icon: React.ReactNode;
  blink?: boolean;       // fixe ou clignote : le diagnostic change
  stopBlink?: boolean;   // conseil de sûreté seulement s'il clignote
  advice?: boolean;      // conseil à lire (sans dire de ne pas rouler)
};

const S = { fill: "none", stroke: "currentColor", strokeWidth: 1.8, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };

export const LIGHTS: Light[] = [
  { id: "moteur", color: "orange", stop: false, blink: true, stopBlink: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M5 9h3V7h4V5h7v2h3l2 3h2v-2h2v8h-2v-2h-2l-3 3h-9l-2-2H8v2H5z" /><path d="M2 10v5M2 12.5h3" /></svg>) },
  { id: "huile", color: "red", stop: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M4 11h3l3-2h8l8-3-6 8H9l-2-3" /><path d="M10 9V7h3M14 14v3h-4" /><path d="M28 13c0 1.2-.8 2-1.5 2S25 14.2 25 13s1.5-3 1.5-3S28 11.8 28 13z" /></svg>) },
  { id: "batterie", color: "red", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><rect x="4" y="7" width="24" height="13" rx="1.5" /><path d="M8 7V5h4v2M20 7V5h4v2M9 13.5h4M11 11.5v4M19 13.5h4" /></svg>) },
  { id: "temperature", color: "red", stop: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M14 4h4v9a3.5 3.5 0 1 1-4 0z" /><path d="M18 7h3M18 10h3" /><path d="M4 20c2-1.5 4 1.5 6 0s4 1.5 6 0 4 1.5 6 0 4 1.5 6 0" /></svg>) },
  { id: "frein", color: "red", stop: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><circle cx="16" cy="12" r="7" /><path d="M7 5a10 10 0 0 0 0 14M25 5a10 10 0 0 1 0 14M16 8.5v4.5" /><circle cx="16" cy="15.6" r=".4" fill="currentColor" /></svg>) },
  { id: "plaquettes", color: "orange", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><circle cx="16" cy="12" r="6" /><path d="M7 5a10 10 0 0 0 0 14M25 5a10 10 0 0 1 0 14" strokeDasharray="2.5 2" /></svg>) },
  { id: "prechauffage", color: "orange", stop: false, blink: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M4 12c2-6 5-6 6 0s4 6 6 0 4-6 6 0 4 6 6 0" /></svg>) },
  { id: "fap", color: "orange", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><rect x="6" y="5" width="20" height="14" rx="3" /><path d="M2 12h4M26 12h4" />
      {[10, 14, 18, 22].flatMap((x) => [9, 15].map((y) => <circle key={`${x}${y}`} cx={x} cy={y} r=".9" fill="currentColor" />))}</svg>) },
  { id: "direction", color: "orange", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><circle cx="14" cy="12" r="8" /><circle cx="14" cy="12" r="2" /><path d="M6.5 10.5h5.5M16.5 10.5h5M14 14v6M27 6v7" /><circle cx="27" cy="17" r=".5" fill="currentColor" /></svg>) },
  { id: "vidange", color: "orange", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M9 19l8.5-8.5a4.5 4.5 0 1 0-3-3L6 16z" /><path d="M20 5.5l-2 2 2 2 2-2" /></svg>) },
  { id: "abs", color: "orange", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><circle cx="16" cy="12" r="8" /><path d="M7 4a11 11 0 0 0 0 16M25 4a11 11 0 0 1 0 16" />
      <text x="16" y="14.6" textAnchor="middle" fontSize="7" fontWeight="700" fill="currentColor" stroke="none" fontFamily="system-ui, sans-serif">ABS</text></svg>) },
  { id: "airbag", color: "red", stop: false, advice: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><circle cx="11" cy="5" r="2" /><path d="M10 9l-1 6h6l2 5M9 15l-2 5" /><path d="M7 9l1.5 6" />
      <circle cx="22" cy="11" r="5" /></svg>) },
  { id: "pneus", color: "orange", stop: false, blink: true, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M8 5c-2 3-2 11 0 14l2-1.5h12l2 1.5c2-3 2-11 0-14" /><path d="M8 19h16" />
      <path d="M16 7.5v5.5" /><circle cx="16" cy="16" r=".5" fill="currentColor" /></svg>) },
  { id: "esp", color: "orange", stop: false, icon: (
    <svg viewBox="0 0 32 24" {...S}><path d="M9 11l2-4h10l2 4v4H9z" /><circle cx="12" cy="15" r="1" /><circle cx="20" cy="15" r="1" />
      <path d="M8 20c1.5-1.5 3 1.5 4.5 0M14 20c1.5-1.5 3 1.5 4.5 0M20 20c1.5-1.5 3 1.5 4.5 0" /></svg>) },
];

const isStop = (l: Light, state: LightState) => l.stop || (state === "clignote" && Boolean(l.stopBlink));
const stopText = (l: Light, state: LightState) =>
  state === "clignote" && l.stopBlink ? t(`lights.${l.id}.stop_clignote`) : t(`lights.${l.id}.stop`);

export default function WarningLights({ selected, onToggle, onState }: {
  selected: LitLight[]; onToggle: (l: Light) => void; onState: (id: string, state: LightState) => void;
}) {
  const lit = selected.map((x) => ({ light: LIGHTS.find((l) => l.id === x.id)!, state: x.state })).filter((x) => x.light);
  const stops = lit.filter((x) => isStop(x.light, x.state));
  const advice = lit.filter((x) => x.light.advice);
  return (
    <div>
      <div className="lights" role="group" aria-label={t("lights.title")}>
        {LIGHTS.map((l) => (
          <button key={l.id} type="button" className={`light light-${l.color}`} aria-pressed={selected.some((x) => x.id === l.id)}
            onClick={() => onToggle(l)}>
            <span className="light-icon" aria-hidden>{l.icon}</span>
            <span className="light-name">{t(`lights.${l.id}`)}</span>
          </button>
        ))}
      </div>
      {/* Fixe ou clignotant : demandé seulement quand cela change le diagnostic */}
      {lit.filter((x) => x.light.blink).map(({ light, state }) => (
        <div key={light.id} className="light-state" role="group" aria-label={t("lights.state.q", { name: t(`lights.${light.id}`) })}>
          <span className="light-state-q">{t("lights.state.q", { name: t(`lights.${light.id}`) })}</span>
          <span className="toggle">
            {(["fixe", "clignote"] as const).map((s) => (
              <button key={s} type="button" aria-pressed={state === s} onClick={() => onState(light.id, s)}>{t(`lights.state.${s}`)}</button>
            ))}
          </span>
        </div>
      ))}
      {stops.length > 0 && (
        <div className="danger" role="alert">{stops.map((x) => stopText(x.light, x.state)).join(" ")}</div>
      )}
      {advice.length > 0 && (
        <p className="notice" role="status">{advice.map((x) => t(`lights.${x.light.id}.advice`)).join(" ")}</p>
      )}
    </div>
  );
}
