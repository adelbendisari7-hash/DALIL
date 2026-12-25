"use client";
// Compte mécanicien : avis demandés par des automobilistes de sa wilaya (05/12/2026). Le cas sans rien qui désigne le
// client ; une réponse en un toucher (« je confirme », une autre cause proposée, une autre pièce, « il faut voir la
// voiture ») et une phrase facultative. Le premier mécanicien qui répond l'emporte.
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { t } from "@/lib/i18n";

type Case = {
  id: number; status: string; created_at: string; vehicle: string | null; text: string; question: string | null;
  dtc_codes: string[]; lights: { id: string; state: string }[]; sound: string[];
  causes: { fault: string; name: string; confidence: number; part: { category_id: number; name: string } }[];
  verdict: string | null; fault: string | null; part: string | null; note: string | null; answered_at: string | null;
};
type Family = { id: number; name: string; children: { id: number; name: string }[] };

function Answer({ c, onDone }: { c: Case; onDone: () => void }) {
  const [pick, setPick] = useState<string>("confirm");   // confirm | fault:<slug> | part | unsure
  const [cat, setCat] = useState<number | null>(null);
  const [families, setFamilies] = useState<Family[] | null>(null);
  const [note, setNote] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  function choose(p: string) {
    setPick(p);
    if (p === "part" && !families) api<Family[]>("/parts/categories").then(setFamilies).catch(() => setFamilies([]));
  }
  async function send() {
    const json: Record<string, unknown> = { note: note.trim() || null };
    if (pick === "confirm" || pick === "unsure") json.verdict = pick;
    else if (pick === "part") Object.assign(json, { verdict: "other", category_id: cat });
    else Object.assign(json, { verdict: "other", fault: pick.slice(6) });
    setBusy(true);
    setErr("");
    try {
      await api(`/mechanic/opinions/${c.id}/answer`, { method: "POST", json });
      onDone();
    } catch (e) {
      setErr(e instanceof ApiError && e.message ? e.message : t("common.error"));
      if (e instanceof ApiError && e.status === 409) setTimeout(onDone, 1500);
    }
    setBusy(false);
  }
  const ready = pick !== "part" || cat !== null;
  return (
    <div className="questions">
      <div className="chips" role="group" aria-label={t("mopinion.your")}>
        <button type="button" className="chip" aria-pressed={pick === "confirm"} onClick={() => choose("confirm")}>
          {t("mopinion.confirm", { cause: c.causes[0]?.name ?? "" })}
        </button>
        {c.causes.slice(1).map((x) => (
          <button key={x.fault} type="button" className="chip" aria-pressed={pick === `fault:${x.fault}`}
            onClick={() => choose(`fault:${x.fault}`)}>{x.name}</button>
        ))}
        <button type="button" className="chip" aria-pressed={pick === "part"} onClick={() => choose("part")}>{t("mopinion.otherPart")}</button>
        <button type="button" className="chip" aria-pressed={pick === "unsure"} onClick={() => choose("unsure")}>{t("mopinion.unsure")}</button>
      </div>
      {pick === "part" && (
        <>
          <label htmlFor={`mo-part-${c.id}`}>{t("result.feedback.choose")}</label>
          <select id={`mo-part-${c.id}`} value={cat ?? ""} onChange={(e) => setCat(e.target.value ? Number(e.target.value) : null)}>
            <option value="">—</option>
            {(families ?? []).map((f) => (
              <optgroup key={f.id} label={f.name}>
                {f.children.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
              </optgroup>
            ))}
          </select>
        </>
      )}
      <label htmlFor={`mo-note-${c.id}`}>
        {t("mopinion.note")} {pick !== "unsure" && <span className="meta">({t("account.optional")})</span>}
      </label>
      <input id={`mo-note-${c.id}`} maxLength={500} value={note} placeholder={t("mopinion.note.placeholder")}
        onChange={(e) => setNote(e.target.value)} />
      {err && <p className="err" role="alert">{err}</p>}
      <div className="actions">
        <button type="button" className="btn btn-primary" disabled={busy || !ready || (pick === "unsure" && !note.trim())} onClick={send}>
          {t("mopinion.send")}
        </button>
      </div>
    </div>
  );
}

export default function MechanicOpinions() {
  const [show, setShow] = useState<"open" | "answered">("open");
  const [list, setList] = useState<Case[] | null>(null);
  const [openId, setOpenId] = useState<number | null>(null);
  const [unverified, setUnverified] = useState(false);   // garage pas encore vérifié : ni lecture ni réponse
  const [round, setRound] = useState(0);   // augmente après une réponse : l'onglet affiché à ce moment est relu
  useEffect(() => {
    let live = true;   // une liste arrivée en retard ne remplace pas celle de l'onglet choisi depuis
    setList(null);
    api<Case[]>(`/mechanic/opinions?status=${show}`).then((l) => { if (live) setList(l); }).catch((e) => {
      if (!live) return;
      setUnverified(e instanceof ApiError && e.code === "garage_not_verified");
      setList([]);
    });
    return () => { live = false; };
  }, [show, round]);

  if (unverified) {
    return (
      <section className="mech-opinions" id="avis">
        <h2>{t("mopinion.title")}</h2>
        <p className="help">{t("mopinion.unverified")}</p>
        <div className="actions"><Link className="btn btn-ghost" href="/espace-magasin">{t("mopinion.unverified.link")}</Link></div>
      </section>
    );
  }
  return (
    <section className="mech-opinions" id="avis">
      <h2>{t("mopinion.title")}</h2>
      <div className="toggle sort-toggle" role="group" aria-label={t("mopinion.title")}>
        {(["open", "answered"] as const).map((k) => (
          <button key={k} type="button" aria-pressed={show === k} onClick={() => setShow(k)}>{t(`mopinion.tab.${k}`)}</button>
        ))}
      </div>
      {!list ? null : list.length === 0 ? <p className="help">{t(`mopinion.empty.${show}`)}</p> : (
        <ul className="list opinion-list">
          {list.map((c) => (
            <li key={c.id} className="opinion-case">
              <strong>{c.vehicle || t("mechanic.car")}</strong>
              <p>« {c.text} »</p>
              {c.question && <p className="meta">{t("mopinion.question")} {c.question}</p>}
              {(c.dtc_codes.length > 0 || c.lights.length > 0 || c.sound.length > 0) && (
                <p className="meta">
                  {[...c.dtc_codes, ...c.lights.map((l) => t(`lights.${l.id}`)), ...c.sound.map((s) => t(`soundtype.${s}`))].join(" · ")}
                </p>
              )}
              <p className="meta">{t("mopinion.dalil")} {c.causes.map((x) => `${x.name} (${Math.round(x.confidence * 100)} %)`).join(", ")}</p>
              {show === "answered" ? (
                <p className="ok">{c.verdict === "confirm" ? t("mopinion.done.confirm") : c.verdict === "unsure" ? t("mopinion.unsure")
                  : t("mopinion.done.other", { what: c.fault ?? c.part ?? "" })}{c.note ? ` : « ${c.note} »` : ""}</p>
              ) : openId === c.id ? (
                <Answer c={c} onDone={() => { setOpenId(null); setRound((n) => n + 1); }} />
              ) : (
                <div className="actions"><button type="button" className="btn btn-ghost" onClick={() => setOpenId(c.id)}>{t("mopinion.answer")}</button></div>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
