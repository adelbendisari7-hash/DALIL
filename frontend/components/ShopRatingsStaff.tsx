"use client";
// Espace magasin, onglet « Avis » (05/12/2026) : les avis des clients, une réponse sous chacun, et le signalement
// d'un avis injurieux ou mensonger (l'administrateur DALIL décide de le masquer).
import { useCallback, useEffect, useState } from "react";
import { RatingItem, type Rating, type RatingSummary } from "@/components/ShopRatings";
import { StarsShow } from "@/components/Stars";
import { api, ApiError } from "@/lib/api";
import { t } from "@/lib/i18n";

function Answer({ shopId, r, onDone }: { shopId: number; r: Rating; onDone: () => void }) {
  const [mode, setMode] = useState<"none" | "reply" | "report">("none");
  const [text, setText] = useState(r.reply ?? "");
  const [err, setErr] = useState("");
  async function send(e: React.FormEvent) {
    e.preventDefault();
    setErr("");
    try {
      await api(`/shops/${shopId}/ratings/${r.id}/${mode}`, { method: "POST", json: mode === "reply" ? { text } : { reason: text } });
      setMode("none");
      onDone();
    } catch (e2) {
      setErr(e2 instanceof ApiError && e2.message ? e2.message : t("common.error"));
    }
  }
  if (mode === "none") {
    return (
      <div className="actions" style={{ marginTop: "0.5rem" }}>
        <button type="button" className="btn btn-ghost" onClick={() => { setText(r.reply ?? ""); setMode("reply"); }}>
          {r.reply ? t("rating.reply.edit") : t("rating.reply")}
        </button>
        {!r.reported && !r.hidden && (
          <button type="button" className="btn btn-ghost" onClick={() => { setText(""); setMode("report"); }}>{t("rating.report")}</button>
        )}
      </div>
    );
  }
  return (
    <form onSubmit={send}>
      <label htmlFor={`ans-${r.id}`}>{mode === "reply" ? t("rating.reply.label") : t("rating.report.label")}</label>
      <textarea id={`ans-${r.id}`} rows={3} maxLength={mode === "reply" ? 500 : 300} value={text} onChange={(e) => setText(e.target.value)} />
      {err && <p className="err" role="alert">{err}</p>}
      <div className="actions">
        <button className="btn btn-primary" disabled={text.trim().length < (mode === "reply" ? 1 : 3)}>{t("rating.reply.send")}</button>
        <button type="button" className="btn btn-ghost" onClick={() => setMode("none")}>{t("common.cancel")}</button>
      </div>
    </form>
  );
}

export default function ShopRatingsStaff({ shopId }: { shopId: number }) {
  const [data, setData] = useState<{ summary: RatingSummary; ratings: Rating[] } | null>(null);
  const load = useCallback(() => {
    api<{ summary: RatingSummary; ratings: Rating[] }>(`/shops/${shopId}/ratings/staff`).then(setData).catch(() => undefined);
  }, [shopId]);
  useEffect(load, [load]);
  if (!data) return null;
  return (
    <section>
      {data.summary.avg != null && <p><StarsShow avg={data.summary.avg} count={data.summary.count} /></p>}
      <p className="help">{t("rating.staff.help")}</p>
      {data.ratings.length === 0 ? <p className="help">{t("rating.none")}</p> : (
        <ul className="list rating-list">
          {data.ratings.map((r) => (
            <RatingItem key={r.id} r={r}>
              {r.hidden && <p className="meta">{t("rating.hidden")}</p>}
              {r.reported && !r.hidden && <p className="meta">{t("rating.reported")}</p>}
              <Answer shopId={shopId} r={r} onDone={load} />
            </RatingItem>
          ))}
        </ul>
      )}
    </section>
  );
}
