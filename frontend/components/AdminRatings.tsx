"use client";
// Administration, onglet « Avis » (05/12/2026) : avis signalés par les magasins (ou masqués), à masquer ou remettre.
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { RatingItem, type Rating } from "@/components/ShopRatings";
import { api } from "@/lib/api";
import { t } from "@/lib/i18n";

type Row = Rating & { shop_id: number; shop: string | null };

export default function AdminRatings() {
  const [status, setStatus] = useState<"reported" | "hidden">("reported");
  const [rows, setRows] = useState<Row[] | null>(null);
  const load = useCallback(() => { api<Row[]>(`/admin/ratings?status=${status}`).then(setRows).catch(() => setRows([])); }, [status]);
  useEffect(load, [load]);

  async function hide(id: number) {
    const reason = window.prompt(t("admin.ratings.reason"));
    if (!reason || reason.trim().length < 3) return;
    await api(`/admin/ratings/${id}/hide`, { method: "POST", json: { reason } }).catch(() => undefined);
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
      {rows && rows.length === 0 && <p className="help">{t("admin.ratings.empty")}</p>}
      <ul className="list rating-list">
        {(rows ?? []).map((r) => (
          <RatingItem key={r.id} r={r}>
            <p className="meta"><Link href={`/magasins/${r.shop_id}`}>{r.shop}</Link>
              {r.report_reason && ` · ${t("admin.ratings.why", { reason: r.report_reason })}`}
              {r.hidden_reason && ` · ${t("admin.ratings.hiddenWhy", { reason: r.hidden_reason })}`}</p>
            <div className="actions" style={{ marginTop: "0.5rem" }}>
              {status === "reported" && <button className="btn" onClick={() => hide(r.id)}>{t("admin.ratings.hide")}</button>}
              <button className="btn btn-ghost" onClick={() => show(r.id)}>{t(status === "reported" ? "admin.ratings.keep" : "admin.ratings.show")}</button>
            </div>
          </RatingItem>
        ))}
      </ul>
    </>
  );
}
