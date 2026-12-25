"use client";
// Administration, onglet « Avis » (05/12/2026) : avis signalés par les magasins (ou masqués), à masquer ou remettre.
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import LoadError from "@/components/LoadError";
import { RatingItem, type Rating } from "@/components/ShopRatings";
import { api } from "@/lib/api";
import { t } from "@/lib/i18n";

type Row = Rating & { shop_id: number; shop: string | null };

export default function AdminRatings() {
  const [status, setStatus] = useState<"reported" | "hidden">("reported");
  const [rows, setRows] = useState<Row[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [hiding, setHiding] = useState<{ id: number; reason: string } | null>(null);   // motif en cours de saisie
  const load = useCallback(() => { setFailed(false); api<Row[]>(`/admin/ratings?status=${status}`).then(setRows).catch(() => setFailed(true)); }, [status]);
  useEffect(load, [load]);

  async function hide(e: React.FormEvent) {
    e.preventDefault();
    if (!hiding || hiding.reason.trim().length < 3) return;
    await api(`/admin/ratings/${hiding.id}/hide`, { method: "POST", json: { reason: hiding.reason.trim() } }).catch(() => undefined);
    setHiding(null);
    load();
  }
  async function show(id: number) {
    await api(`/admin/ratings/${id}/show`, { method: "POST" }).catch(() => undefined);
    load();
  }
  return (
    <>
      <div className="toggle sort-toggle" role="group" aria-label={t("admin.tab.ratings")}>
        {(["reported", "hidden"] as const).map((k) => (
          <button key={k} type="button" aria-pressed={status === k} onClick={() => setStatus(k)}>{t(`admin.ratings.${k}`)}</button>
        ))}
      </div>
      {failed && <LoadError retry={load} />}
      {!failed && rows && rows.length === 0 && <p className="help">{t("admin.ratings.empty")}</p>}
      <ul className="list rating-list">
        {(rows ?? []).map((r) => (
          <RatingItem key={r.id} r={r}>
            <p className="meta"><Link href={`/magasins/${r.shop_id}`}>{r.shop}</Link>
              {r.report_reason && ` · ${t("admin.ratings.why", { reason: r.report_reason })}`}
              {r.hidden_reason && ` · ${t("admin.ratings.hiddenWhy", { reason: r.hidden_reason })}`}</p>
            <div className="actions" style={{ marginTop: "0.5rem" }}>
              {status === "reported" && <button className="btn" aria-expanded={hiding?.id === r.id}
                onClick={() => setHiding(hiding?.id === r.id ? null : { id: r.id, reason: "" })}>{t("admin.ratings.hide")}</button>}
              <button className="btn btn-ghost" onClick={() => show(r.id)}>{t(status === "reported" ? "admin.ratings.keep" : "admin.ratings.show")}</button>
            </div>
            {hiding?.id === r.id && (
              <form className="actions answer-form" onSubmit={hide} style={{ alignItems: "flex-end" }}>
                <div>
                  <label htmlFor={`why-${r.id}`}>{t("admin.ratings.reason")}</label>
                  <input id={`why-${r.id}`} autoFocus minLength={3} maxLength={200} required value={hiding.reason}
                    onChange={(e) => setHiding({ id: r.id, reason: e.target.value })} />
                </div>
                <button className="btn">{t("admin.ratings.hide")}</button>
              </form>
            )}
          </RatingItem>
        ))}
      </ul>
    </>
  );
}
