"use client";
// « Enregistrer le bruit » sur l'accueil, à côté de la dictée : 15 s de son envoyées au serveur (POST /diagnosis/sound),
// qui dit à quoi ressemble le bruit. Le bruit reconnu part ensuite avec le diagnostic, comme les voyants.
// Avec une voiture du compte qui a son empreinte, le serveur la compare en plus à son son habituel.
import { useEffect, useRef, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { t } from "@/lib/i18n";
import { recordingSupported, startRecording, type Recording } from "@/lib/recorder";

export type Heard = { type: string; p: number };
type Like = { type: string; p: number; text: string };
type Answer = {
  verdict: "normal" | "inhabituel" | "pas_moteur" | null;
  types: Like[];
  engine_sound: Heard[];
  empreinte: { verdict: "normal" | "a_surveiller" | "different" } | null;
};
const SECONDS = 15;

export default function SoundInput({ carId, onChange }: { carId: number | null; onChange: (s: Heard[]) => void }) {
  const [left, setLeft] = useState(0);
  const [level, setLevel] = useState(0);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const rec = useRef<Recording | null>(null);
  useEffect(() => () => rec.current?.cancel(), []);

  async function record() {
    setMsg(""); setAnswer(null); onChange([]);
    if (!window.isSecureContext) return setMsg(t("sound.insecure"));
    if (!recordingSupported()) return setMsg(t("sound.unsupported"));
    try {
      rec.current = await startRecording();
    } catch {
      return setMsg(t("sound.denied"));
    }
    for (let s = SECONDS; s > 0; s--) {
      setLeft(s);
      for (let k = 0; k < 4; k++) {
        await new Promise((r) => setTimeout(r, 250));
        setLevel(rec.current?.level() ?? 0);
      }
    }
    setLeft(0);
    const wav = await rec.current.stop();
    rec.current = null;
    const body = new FormData();
    body.append("file", wav, "bruit.wav");
    setBusy(true);
    try {
      const q = carId ? `?user_vehicle_id=${carId}` : "";
      const a = await api<Answer>(`/diagnosis/sound${q}`, { method: "POST", body });
      setAnswer(a);
      onChange(a.engine_sound);
    } catch (e) {
      setMsg(e instanceof ApiError && e.message ? e.message : t("sound.error"));
    } finally {
      setBusy(false);
    }
  }

  function remove() {
    setAnswer(null);
    onChange([]);
  }

  const recording = left > 0;
  const kept = answer?.engine_sound.length ?? 0;
  const tone = !answer ? "" : kept ? "different" : answer.verdict === "pas_moteur" ? "a_surveiller" : "normal";

  return (
    <div className="sound-input">
      {recording ? (
        <div className="sound-rec" role="status" aria-live="polite">
          <span className="rec-dot" aria-hidden />
          {t("sound.recording", { s: left })}
          <span className="rec-level" aria-hidden><span style={{ width: `${Math.min(100, level * 140)}%` }} /></span>
        </div>
      ) : (
        <button type="button" className="btn btn-ghost" disabled={busy} onClick={record}>
          {answer ? t("noise.again") : t("noise.start")}
        </button>
      )}
      {busy && <span className="status" role="status">{t("noise.analysing")}</span>}
      {msg && <span className="status" role="alert">{msg}</span>}
      {answer && !recording && (
        <div className={`sound-result is-${tone}`} role="status">
          {answer.verdict && <p className="sound-verdict">{t(`noise.verdict.${answer.verdict}`)}</p>}
          {answer.empreinte && <p>{t("noise.fingerprint", { what: t(`sound.verdict.${answer.empreinte.verdict}`) })}</p>}
          {answer.verdict === "inhabituel" && answer.types.length > 0 && (
            <p>{t("sound.like", { what: answer.types.slice(0, 2).map((r) => r.text).join(t("sound.like.or")) })}</p>
          )}
          {kept > 0 ? (
            <p className="help">
              {t("noise.kept")}{" "}
              <button type="button" className="link-btn" onClick={remove}>{t("noise.remove")}</button>
            </p>
          ) : answer.verdict !== "pas_moteur" && <p className="help">{t("noise.normal.help")}</p>}
        </div>
      )}
      {!answer && !recording && !busy && !msg && <p className="help">{t("noise.help")}</p>}
    </div>
  );
}
