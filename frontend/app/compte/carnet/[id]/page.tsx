"use client";
// Carnet de la voiture à imprimer ou à enregistrer en PDF (05/12/2026) : « Enregistrer en PDF » ouvre l'impression du
// téléphone, qui propose « Enregistrer au format PDF ». Version « pour un acheteur » : sans montants ni remarques, ni
// assurance. Ni le numéro ni le nom du client n'y figurent.
import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import Loading from "@/components/Logo";
import { api, ApiError, type Paper, type UserCar } from "@/lib/api";
import { iso, fmtDA, fmtKm, locale, t } from "@/lib/i18n";

type Visit = { id: number; done_on: string; km: number | null; price: number | null; place: string | null; note: string | null;
  shop: { id: number; name: string } | null; operations: { id: number; item: string; name: string }[] };
type Booklet = {
  vehicle: UserCar; generated_on: string; prices: boolean; visits: Visit[]; papers: Paper[];
  upcoming: { item: string; name: string; status: string; next_km: number | null; next_date: string | null; every_km: number; every_months: number }[];
  fuel: { count: number; average: number | null; last: number | null; spent_12_months?: number };
  recalls: number;
  expenses?: { total: number; last_12: { total: number; per_km: number | null } };
};

const day = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString(locale(), { dateStyle: "medium" }) : "—");

export default function BookletPage() {
  const { id } = useParams<{ id: string }>();
  const [prices, setPrices] = useState(true);
  const [b, setB] = useState<Booklet | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    setB(null);
    api<Booklet>(`/me/vehicles/${id}/booklet?prices=${prices}`).then(setB)
      .catch((e) => setErr(e instanceof ApiError && e.status === 401 ? t("booklet.login")
        : e instanceof ApiError && e.status === 404 ? t("booklet.notFound") : t("common.error")));
  }, [id, prices]);

  if (err) return <p className="err" role="alert">{err} <Link href="/compte">{t("booklet.back")}</Link></p>;
  if (!b) return <Loading />;
  const v = b.vehicle;
  return (
    <article className="booklet">
      <div className="no-print booklet-tools">
        <Link href="/compte" className="link-btn">{t("booklet.back")}</Link>
        <div className="toggle sort-toggle" role="group" aria-label={t("booklet.version")}>
          <button type="button" aria-pressed={prices} onClick={() => setPrices(true)}>{t("booklet.mine")}</button>
          <button type="button" aria-pressed={!prices} onClick={() => setPrices(false)}>{t("booklet.buyer")}</button>
        </div>
        <p className="help">{t(prices ? "booklet.mine.help" : "booklet.buyer.help")}</p>
        <button type="button" className="btn btn-primary btn-block" onClick={() => window.print()}>{t("booklet.print")}</button>
      </div>

      <header className="booklet-head">
        <img src="/logo.svg" alt="DALIL" width={110} height={32} />
        <h1>{t("booklet.title")}</h1>
        <p className="booklet-car"><strong>{v.display}</strong> · <span className="plate">{v.plate}</span></p>
        <p className="meta">
          {[v.mileage_km != null && t("booklet.km", { km: fmtKm(v.mileage_km) }), v.vin && `${t("booklet.vin")} ${v.vin}`,
            t("booklet.on", { date: day(b.generated_on) })].filter(Boolean).map(iso).join(" · ")}
        </p>
      </header>

      <section>
        <h2>{t("booklet.visits")}</h2>
        {b.visits.length === 0 ? <p className="help">{t("booklet.visits.none")}</p> : (
          <table className="booklet-table">
            <thead><tr><th>{t("booklet.col.date")}</th><th>{t("booklet.col.km")}</th><th>{t("booklet.col.ops")}</th>
              <th>{t("booklet.col.where")}</th>{b.prices && <th>{t("booklet.col.price")}</th>}</tr></thead>
            <tbody>
              {b.visits.map((x) => (
                <tr key={x.id}>
                  <td>{day(x.done_on)}</td>
                  <td>{x.km != null ? fmtKm(x.km) : "—"}</td>
                  <td>{x.operations.map((o) => o.name).join(", ")}{x.note ? <span className="meta"> ({x.note})</span> : null}</td>
                  <td>{x.shop?.name ?? x.place ?? "—"}</td>
                  {b.prices && <td>{x.price != null ? fmtDA(x.price) : "—"}</td>}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section>
        <h2>{t("booklet.papers")}</h2>
        {b.papers.length === 0 ? <p className="help">{t("booklet.papers.none")}</p> : (
          <table className="booklet-table">
            <thead><tr><th>{t("booklet.col.paper")}</th><th>{t("booklet.col.done")}</th><th>{t("booklet.col.until")}</th>
              {b.prices && <th>{t("booklet.col.price")}</th>}</tr></thead>
            <tbody>
              {b.papers.map((p) => (
                <tr key={p.id}>
                  <td>{t(`papers.${p.kind}`)}{p.provider ? ` (${p.provider})` : ""}</td>
                  <td>{day(p.done_on)}</td><td>{day(p.valid_until)}</td>
                  {b.prices && <td>{p.price != null ? fmtDA(p.price) : "—"}</td>}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section>
        <h2>{t("booklet.next")}</h2>
        <ul className="list booklet-next">
          {b.upcoming.map((u) => (
            <li key={u.item}>
              <span><strong>{u.name}</strong>{" "}
                <span className="meta">
                  {u.status === "check" ? t("booklet.next.check")
                    : [u.next_km != null && fmtKm(u.next_km), u.next_date && day(u.next_date)].filter(Boolean).join(t("booklet.or")) || t("booklet.next.every", { km: fmtKm(u.every_km) })}
                </span>
              </span>
            </li>
          ))}
        </ul>
        <p className="help">{t("booklet.next.help")}</p>
      </section>

      {(b.fuel.count > 0 || b.expenses) && (
        <section>
          <h2>{t("booklet.costs")}</h2>
          <ul className="list">
            {b.fuel.average != null && <li><span>{t("booklet.fuel", { l: b.fuel.average.toLocaleString(locale()), n: b.fuel.count })}</span></li>}
            {b.expenses && <li><span>{t("booklet.total", { total: fmtDA(b.expenses.total), y: fmtDA(b.expenses.last_12.total) })}</span></li>}
            {b.expenses?.last_12.per_km != null && <li><span>{t("booklet.perKm", { v: fmtDA(b.expenses.last_12.per_km) })}</span></li>}
          </ul>
        </section>
      )}
      {b.recalls > 0 && <p className="meta">{t("booklet.recalls", { n: b.recalls })}</p>}
      <p className="booklet-foot meta">{t("booklet.foot")}</p>
    </article>
  );
}
