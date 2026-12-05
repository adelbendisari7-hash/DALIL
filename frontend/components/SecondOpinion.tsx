"use client";
// Deuxième avis d'un mécanicien (05/12/2026), sous le résultat d'un diagnostic. Le client envoie son diagnostic aux
// mécaniciens de sa wilaya (ni son nom ni son numéro ne leur sont montrés) ; le premier qui répond confirme la cause
// ou en nomme une autre. Réservé aux diagnostics faits avec un compte.
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError, session } from "@/lib/api";
import { t } from "@/lib/i18n";

export type Opinion = {
  id: number; status: "open" | "answered"; question: string | null; created_at: string; answered_at: string | null;
  verdict: "confirm" | "other" | "unsure" | null; fault: string | null; part: { category_id: number; name: string } | null;
  note: string | null; garage: { id: number; name: string } | null;
};

export default function SecondOpinion({ sessionId, firstCause }: { sessionId: number; firstCause: string }) {
  const [logged, setLogged] = useState<boolean | null>(null);
  const [op, setOp] = useState<Opinion | null | undefined>(undefined);
  const [asking, setAsking] = useState(false);
  const [question, setQuestion] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const ok = session.loggedIn();
    setLogged(ok);
    if (!ok) return;
    // 404 : diagnostic fait sans compte (ou par un autre appareil non connecté) : pas d'avis possible
    api<{ opinion: Opinion | null }>(`/diagnosis/${sessionId}/second-opinion`, { background: true })
      .then((r) => { setOp(r.opinion); if (r.opinion?.status === "answered") window.dispatchEvent(new Event("dalil-alerts")); })
      .catch(() => setOp(null));
  }, [sessionId]);

  async function ask() {
    setBusy(true);
    setErr("");
    try {
      setOp(await api<Opinion>(`/diagnosis/${sessionId}/second-opinion`, { method: "POST", json: { question: question.trim() || null } }));
      setAsking(false);
    } catch (e) {
      setErr(e instanceof ApiError && e.status === 404 ? t("opinion.noAccount") : e instanceof ApiError && e.message ? e.message : t("common.error"));
    }
    setBusy(false);
  }
  async function cancel() {
    setBusy(true);
    await api(`/diagnosis/${sessionId}/second-opinion`, { method: "DELETE" }).catch(() => undefined);
    setOp(null);
    setBusy(false);
  }

  if (logged === null) return null;
  if (!logged) {
    return (
      <div className="opinion">
        <p className="help">{t("opinion.login")} <Link href={`/connexion?next=/`}>{t("nav.login")}</Link></p>
      </div>
    );
  }
  if (op === undefined) return null;

  if (op?.status === "answered") {
    const what = op.verdict === "confirm" ? t("opinion.confirm", { cause: op.fault ?? firstCause })
      : op.verdict === "other" ? t("opinion.other", { what: op.fault ?? op.part?.name ?? "" })
      : t("opinion.unsure");
    return (
      <div className="opinion is-answered" role="status">
        <h3>{t("opinion.answered")}</h3>
        <p><strong>{what}</strong></p>
        {op.verdict === "other" && op.part && op.fault && <p className="meta">{t("result.part")} : {op.part.name}</p>}
        {op.note && <p>« {op.note} »</p>}
        {op.garage && <p className="meta">{t("opinion.garage")} <Link href={`/magasins/${op.garage.id}`}>{op.garage.name}</Link></p>}
        <p className="help">{t("opinion.caution")}</p>
      </div>
    );
  }
  if (op?.status === "open") {
    return (
      <div className="opinion" role="status">
        <p><strong>{t("opinion.waiting")}</strong></p>
        <p className="help">{t("opinion.waiting.help")}</p>
        <button type="button" className="link-btn" disabled={busy} onClick={cancel}>{t("opinion.cancel")}</button>
      </div>
    );
  }
  return (
    <div className="opinion">
      {!asking ? (
        <button type="button" className="btn btn-ghost" onClick={() => setAsking(true)}>{t("opinion.ask")}</button>
      ) : (
        <>
          <p className="help" style={{ marginTop: 0 }}>{t("opinion.ask.help")}</p>
          <label htmlFor="op-question">{t("opinion.question")} <span className="meta">({t("account.optional")})</span></label>
          <input id="op-question" maxLength={300} value={question} placeholder={t("opinion.question.placeholder")}
            onChange={(e) => setQuestion(e.target.value)} />
          {err && <p className="err" role="alert">{err}</p>}
          <div className="actions">
            <button type="button" className="btn btn-primary" disabled={busy} onClick={ask}>{t("opinion.send")}</button>
            <button type="button" className="btn btn-ghost" disabled={busy} onClick={() => setAsking(false)}>{t("common.cancel")}</button>
          </div>
        </>
      )}
    </div>
  );
}
