"use client";
import { useEffect, useState } from "react";
import { api, type UserCar } from "@/lib/api";
import { t, locale, fmtDA, fmtKm } from "@/lib/i18n";
import Loading from "@/components/Logo";

type ByKind = Partial<Record<Kind, number>>;
type Kind = "carburant" | "entretien" | "reparations" | "assurance" | "controle";
type Data = {
  last_12: { total: number; by_kind: ByKind; km: number | null; per_km: number | null };
  months: { month: string; total: number; by_kind: ByKind }[];
  years: { year: number; total: number; by_kind: ByKind }[];
  total: number;
  unpriced: { visits: number; papers: number; fuel: number };
};

const monthName = (key: string, style: "short" | "long" = "long") =>
  new Date(`${key}-15T12:00:00Z`).toLocaleDateString(locale(), { month: style, year: style === "long" ? "numeric" : undefined });

/** Postes rangés du plus cher au moins cher, avec une barre proportionnelle (une seule teinte : c'est une grandeur). */
function KindBars({ byKind, label }: { byKind: ByKind; label: string }) {
  const rows = (Object.entries(byKind) as [Kind, number][]).sort((a, b) => b[1] - a[1]);
  const max = Math.max(...rows.map((r) => r[1]), 1);
  return (
    <table className="cost-kinds">
      <caption className="sr-label">{label}</caption>
      <tbody>
        {rows.map(([k, v]) => (
          <tr key={k}>
            <th scope="row">{t(`costs.kind.${k}`)}</th>
            <td className="cost-amount">{fmtDA(v)}</td>
            <td className="cost-bar-cell" aria-hidden><span className="cost-bar" style={{ width: `${(v / max) * 100}%` }} /></td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** Ce que coûte la voiture : 12 derniers mois (postes, mois, au kilomètre) et chaque année. Tout vient de ce que le
 * client a noté dans le carnet, les papiers et les pleins. */
export default function Expenses({ car }: { car: UserCar }) {
  const [data, setData] = useState<Data | null>(null);
  const [failed, setFailed] = useState(false);
  const [hover, setHover] = useState<number | null>(null);

  useEffect(() => {
    api<Data>(`/me/vehicles/${car.id}/expenses`).then(setData).catch(() => setFailed(true));
  }, [car.id]);

  if (failed) return <p className="err" role="alert">{t("common.error")}</p>;
  if (!data) return <Loading />;
  if (data.total === 0) return <div className="maintenance costs"><p className="help">{t("costs.empty")}</p></div>;

  const last = data.last_12;
  const maxMonth = Math.max(...data.months.map((m) => m.total), 1);
  const missing = data.unpriced.visits + data.unpriced.papers + data.unpriced.fuel;
  const shown = hover != null ? data.months[hover] : null;

  return (
    <div className="maintenance costs">
      <div className="cost-hero">
        <span className="cost-hero-label">{t("costs.last12")}</span>
        <strong className="cost-hero-value">{fmtDA(last.total)}</strong>
        {last.per_km != null && last.km != null && (
          <span className="meta">{t("costs.perKm", { n: last.per_km.toLocaleString(locale()), km: fmtKm(last.km) })}</span>
        )}
      </div>

      {last.total > 0 && <KindBars byKind={last.by_kind} label={t("costs.byKind")} />}

      {last.total > 0 && (
        <figure className="cost-months">
          <figcaption className="label-like">{t("costs.byMonth")}</figcaption>
          <p className="cost-month-readout" aria-live="polite">
            {shown ? <>{monthName(shown.month)} · <strong>{fmtDA(shown.total)}</strong></> : t("costs.touch")}
          </p>
          <div className="cost-chart" onMouseLeave={() => setHover(null)}>
            {data.months.map((m, i) => (
              <button key={m.month} type="button" className="cost-col" aria-pressed={hover === i}
                aria-label={`${monthName(m.month)} : ${fmtDA(m.total)}`}
                onMouseEnter={() => setHover(i)} onFocus={() => setHover(i)} onClick={() => setHover(hover === i ? null : i)}>
                <span className="cost-col-bar" style={{ height: m.total ? `${Math.max((m.total / maxMonth) * 100, 3)}%` : 0 }} />
              </button>
            ))}
          </div>
          <div className="cost-axis" aria-hidden>
            <span>{monthName(data.months[0].month, "short")}</span>
            <span>{monthName(data.months[11].month, "short")}</span>
          </div>
          <details className="cost-table">
            <summary>{t("costs.table")}</summary>
            <table>
              <thead><tr><th scope="col">{t("costs.month")}</th><th scope="col">{t("costs.amount")}</th></tr></thead>
              <tbody>
                {data.months.filter((m) => m.total > 0).map((m) => (
                  <tr key={m.month}><th scope="row">{monthName(m.month)}</th><td>{fmtDA(m.total)}</td></tr>
                ))}
              </tbody>
            </table>
          </details>
        </figure>
      )}

      {data.years.length > 0 && (
        <>
          <h4 className="label-like">{t("costs.byYear")}</h4>
          <ul className="carnet-list">
            {data.years.map((y) => (
              <li key={y.year} className="visit">
                <div className="status-head"><strong>{y.year}</strong><strong>{fmtDA(y.total)}</strong></div>
                <span className="meta">
                  {(Object.entries(y.by_kind) as [Kind, number][]).sort((a, b) => b[1] - a[1])
                    .map(([k, v]) => `${t(`costs.kind.${k}`)} ${fmtDA(v)}`).join(" · ")}
                </span>
              </li>
            ))}
          </ul>
        </>
      )}
      {missing > 0 && <p className="help">{t("costs.unpriced", { n: missing })}</p>}
      <p className="help">{t("costs.how")}</p>
    </div>
  );
}
