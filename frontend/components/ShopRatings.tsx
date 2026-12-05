"use client";
// Notes et avis des clients sur la fiche d'un magasin, d'une casse ou d'un garage (05/12/2026) : moyenne et
// répartition des étoiles, avis du plus récent au plus ancien (prénom seulement), « Avis vérifié » après un vrai
// contact, réponse du magasin ; formulaire pour donner, modifier ou retirer son avis (compte connecté).
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { StarsInput, StarsShow } from "@/components/Stars";
import { api, ApiError, session } from "@/lib/api";
import { locale, t } from "@/lib/i18n";

export type Rating = {
  id: number; stars: number; welcome: number | null; comment: string | null; verified: boolean; author: string;
  date: string; reply: string | null; reply_date: string | null; mine: boolean;
  reported?: boolean; report_reason?: string | null; hidden?: boolean; hidden_reason?: string | null;
};
export type RatingSummary = { avg: number | null; count: number; verified: number; distribution: Record<string, number>;
  welcome_avg: number | null };
type Data = { summary: RatingSummary; ratings: Rating[]; mine: Rating | null; can_rate: boolean; staff: boolean };

export const dayText = (d: string) => new Date(`${d}T12:00:00`).toLocaleDateString(locale(), { day: "numeric", month: "long", year: "numeric" });

export function RatingItem({ r, children }: { r: Rating; children?: React.ReactNode }) {
  return (
    <li className="rating-item">
      <div className="rating-head">
        <StarsShow avg={r.stars} small />
        <span><strong>{r.author}</strong> <span className="meta">· {dayText(r.date)}</span></span>
        {r.verified && <span className="badge-verified">{t("rating.verified")}</span>}
      </div>
      {r.welcome != null && <p className="meta rating-welcome">{t("rating.welcome.short", { n: r.welcome })}</p>}
      {r.comment && <p className="rating-text">{r.comment}</p>}
      {r.reply && (
        <div className="rating-reply">
          <strong>{t("rating.reply.from")}</strong>
          <p>{r.reply}</p>
        </div>
      )}
      {children}
    </li>
  );
}

function Distribution({ s }: { s: RatingSummary }) {
  return (
    <ul className="rating-bars" aria-label={t("rating.distribution")}>
      {[5, 4, 3, 2, 1].map((i) => {
        const n = s.distribution[String(i)] ?? 0;
        return (
          <li key={i}>
            <span>{i}★</span>
            <span className="rating-bar"><span style={{ width: `${s.count ? (100 * n) / s.count : 0}%` }} /></span>
            <span className="meta">{n}</span>
          </li>
        );
      })}
    </ul>
  );
}

function RatingForm({ shopId, mine, onSaved }: { shopId: number; mine: Rating | null; onSaved: () => void }) {
  const [stars, setStars] = useState<number | null>(mine?.stars ?? null);
  const [welcome, setWelcome] = useState<number | null>(mine?.welcome ?? null);
  const [comment, setComment] = useState(mine?.comment ?? "");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  async function save(e: React.FormEvent) {
    e.preventDefault();
    if (!stars) return setMsg({ ok: false, text: t("rating.stars.required") });
    setBusy(true);
    setMsg(null);
    try {
      await api(`/shops/${shopId}/rating`, { method: "PUT", json: { stars, welcome, comment: comment.trim() || null } });
      setMsg({ ok: true, text: t("rating.saved") });
      onSaved();
    } catch (err) {
      setMsg({ ok: false, text: err instanceof ApiError && err.message ? err.message : t("common.error") });
    }
    setBusy(false);
  }
  async function remove() {
    if (!window.confirm(t("rating.delete.confirm"))) return;
    try {
      await api(`/shops/${shopId}/rating`, { method: "DELETE" });
      setStars(null); setWelcome(null); setComment("");
      onSaved();
    } catch {
      setMsg({ ok: false, text: t("common.error") });
    }
  }

  return (
    <form className="rating-form" onSubmit={save} noValidate>
      <StarsInput name="stars" legend={t("rating.your")} value={stars} onChange={setStars} />
      <StarsInput name="welcome" legend={t("rating.welcome")} value={welcome} onChange={setWelcome} optional />
      <label htmlFor="rating-comment">{t("rating.comment")} <span className="meta">({t("account.optional")})</span></label>
      <textarea id="rating-comment" rows={3} maxLength={500} value={comment} onChange={(e) => setComment(e.target.value)} />
      <p className="help">{t("rating.comment.help")}</p>
      {msg && <p className={msg.ok ? "ok" : "err"} role={msg.ok ? "status" : "alert"}>{msg.text}</p>}
      <div className="actions">
        <button className="btn btn-primary" disabled={busy}>{mine ? t("rating.update") : t("rating.send")}</button>
        {mine && <button type="button" className="btn btn-ghost" onClick={remove}>{t("rating.delete")}</button>}
      </div>
    </form>
  );
}

export default function ShopRatings({ shopId }: { shopId: number }) {
  const [data, setData] = useState<Data | null>(null);
  const [open, setOpen] = useState(false);
  const [loggedIn, setLoggedIn] = useState(false);
  const load = useCallback(() => {
    api<Data>(`/shops/${shopId}/ratings`).then(setData).catch(() => undefined);
  }, [shopId]);
  useEffect(() => { setLoggedIn(session.loggedIn()); load(); }, [load]);
  if (!data) return null;
  const s = data.summary;

  return (
    <section className="card ratings" aria-labelledby="ratings-title">
      <h2 id="ratings-title" className="card-title">{t("rating.title")}</h2>
      {s.count === 0 ? (
        <p className="help" style={{ marginTop: 0 }}>{t("rating.none")}</p>
      ) : (
        <div className="rating-summary">
          <div>
            <StarsShow avg={s.avg!} count={s.count} />
            <p className="meta">{t("rating.verifiedCount", { n: s.verified })}
              {s.welcome_avg != null && ` · ${t("rating.welcome.avg", { n: s.welcome_avg.toFixed(1).replace(".", ",") })}`}</p>
          </div>
          <Distribution s={s} />
        </div>
      )}
      {data.ratings.length > 0 && (
        <ul className="list rating-list">{data.ratings.map((r) => <RatingItem key={r.id} r={r} />)}</ul>
      )}
      {data.can_rate && (open || data.mine ? (
        <RatingForm shopId={shopId} mine={data.mine} onSaved={load} />
      ) : (
        <div className="actions"><button type="button" className="btn" onClick={() => setOpen(true)}>{t("rating.give")}</button></div>
      ))}
      {!loggedIn && (
        <p className="help"><Link href={`/connexion?next=/magasins/${shopId}`}>{t("rating.login")}</Link></p>
      )}
    </section>
  );
}
