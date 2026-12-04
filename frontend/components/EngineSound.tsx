"use client";
// « Votre moteur sonne-t-il comme d'habitude ? » : empreinte de la voiture en bon état, puis contrôles.
// Les enregistrements ne quittent le téléphone que pour être analysés ; le serveur n'en garde que l'empreinte.
import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, type UserCar } from "@/lib/api";
import { t, locale } from "@/lib/i18n";
import { recordingSupported, startRecording, type Recording } from "@/lib/recorder";
import Loading from "@/components/Logo";

type Hint = { zone: string; text: string; parts: string[] };
type Check = { id: number; score: number; verdict: "normal" | "a_surveiller" | "different"; details: { hints: Hint[] }; created_at: string };
type StateInfo = { takes: number; ready: boolean; max_takes: number; checks: Check[] };
type Status = { states: Record<"ralenti" | "accelere", StateInfo>; general_model?: boolean };
type Like = { type: string; p: number; text: string };
type Listen = { verdict: "normal" | "inhabituel" | "pas_moteur"; ressemble: Like[] };
type Result = { verdict: Check["verdict"]; score: number; hints: Hint[]; ressemble?: Like[] };
const STATES = ["ralenti", "accelere"] as const;
const SECONDS = 15;

export default function EngineSound({ car }: { car: UserCar }) {
  const [st, setSt] = useState<(typeof STATES)[number]>("ralenti");
  const [data, setData] = useState<Status | null>(null);
  const [msg, setMsg] = useState("");
  const [left, setLeft] = useState(0);
  const [level, setLevel] = useState(0);
  const [result, setResult] = useState<Result | null>(null);
  const [listen, setListen] = useState<Listen | null>(null);
  const rec = useRef<Recording | null>(null);
  const base = `/me/vehicles/${car.id}/sound`;

  const load = useCallback(() => api<Status>(base).then(setData).catch(() => setMsg(t("sound.loadError"))), [base]);
  useEffect(() => { void load(); return () => rec.current?.cancel(); }, [load]);

  async function record(kind: "reference" | "check" | "listen") {
    setMsg(""); setResult(null); setListen(null);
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
    body.append("file", wav, "moteur.wav");
    try {
      if (kind === "listen") {
        setListen(await api<Listen>(`${base}/listen`, { method: "POST", body }));
      } else if (kind === "reference") {
        setData(await api<Status>(`${base}/reference?state=${st}`, { method: "POST", body }));
      } else {
        setResult(await api<Result>(`${base}/check?state=${st}`, { method: "POST", body }));
        void load();
      }
    } catch (e) {
      setMsg(e instanceof ApiError && e.message ? e.message : t("sound.error"));
    }
  }

  async function reset() {
    if (!window.confirm(t("sound.reset.confirm"))) return;
    await api(`${base}/reference?state=${st}`, { method: "DELETE" }).catch(() => undefined);
    setResult(null);
    void load();
  }

  if (!data) return msg ? <p className="err">{msg}</p> : <Loading />;
  const info = data.states[st];
  const recording = left > 0;
  const shown: Result | null = result ?? (info.checks[0] ? { verdict: info.checks[0].verdict, score: info.checks[0].score, hints: info.checks[0].details.hints } : null);

  return (
    <section className="engine-sound" aria-labelledby={`sound-title-${car.id}`}>
      <h4 id={`sound-title-${car.id}`}>{t("sound.title")}</h4>
      <p className="help">{t("sound.lead")}</p>
      <div className="tabs" role="tablist" aria-label={t("sound.state")}>
        {STATES.map((s) => (
          <button key={s} type="button" role="tab" aria-selected={st === s}
            disabled={recording} onClick={() => { setSt(s); setResult(null); setMsg(""); }}>
            {t(`sound.state.${s}`)}
          </button>
        ))}
      </div>
      <ol className="sound-steps">
        <li>{t(`sound.how.${st}`)}</li>
        <li>{t("sound.how.place")}</li>
        <li>{t("sound.how.quiet")}</li>
      </ol>

      {recording ? (
        <div className="sound-rec" role="status" aria-live="polite">
          <span className="rec-dot" aria-hidden />
          {t("sound.recording", { s: left })}
          <span className="rec-level" aria-hidden><span style={{ width: `${Math.min(100, level * 140)}%` }} /></span>
        </div>
      ) : !info.ready ? (
        <div className="sound-ref">
          <p>{t("sound.ref.status", { n: info.takes, min: 2 })}</p>
          <button type="button" className="btn" onClick={() => record("reference")}>
            {info.takes === 0 ? t("sound.ref.first") : t("sound.ref.next")}
          </button>
          {data.general_model && (
            <button type="button" className="link-btn" onClick={() => record("listen")}>{t("sound.listen")}</button>
          )}
        </div>
      ) : (
        <div className="sound-ready">
          <p className="ok">{t("sound.ready", { n: info.takes })}</p>
          <button type="button" className="btn" onClick={() => record("check")}>{t("sound.check")}</button>
          {info.takes < info.max_takes && (
            <button type="button" className="link-btn" onClick={() => record("reference")}>{t("sound.ref.more")}</button>
          )}
        </div>
      )}
      {msg && <p className="err" role="alert">{msg}</p>}

      {shown && !recording && (
        <div className={`sound-result is-${shown.verdict}`} role="status">
          <p className="sound-verdict">{t(`sound.verdict.${shown.verdict}`)}</p>
          {shown.hints.length > 0 && (
            <ul>{shown.hints.map((h) => <li key={h.zone}>{h.text}</li>)}</ul>
          )}
          {shown.ressemble && shown.ressemble.length > 0 && (
            <p>{t("sound.like", { what: shown.ressemble.map((r) => r.text).join(t("sound.like.or")) })}</p>
          )}
          {shown.verdict !== "normal" && <p className="help">{t("sound.advice")}</p>}
        </div>
      )}

      {listen && !recording && (
        <div className={`sound-result is-${listen.verdict === "inhabituel" ? "different" : listen.verdict === "normal" ? "normal" : "a_surveiller"}`} role="status">
          <p className="sound-verdict">{t(`sound.listen.${listen.verdict}`)}</p>
          {listen.ressemble.length > 0 && <p>{t("sound.like", { what: listen.ressemble.map((r) => r.text).join(t("sound.like.or")) })}</p>}
          <p className="help">{t("sound.listen.help")}</p>
        </div>
      )}

      {info.checks.length > 0 && (
        <details className="sound-history">
          <summary>{t("sound.history")}</summary>
          <ul>
            {info.checks.map((c) => (
              <li key={c.id}>{new Date(c.created_at).toLocaleDateString(locale())} : {t(`sound.verdict.${c.verdict}`)}</li>
            ))}
          </ul>
        </details>
      )}
      {info.takes > 0 && !recording && (
        <button type="button" className="link-btn is-danger" onClick={reset}>{t("sound.reset")}</button>
      )}
      <p className="help">{t("sound.disclaimer")}</p>
    </section>
  );
}
