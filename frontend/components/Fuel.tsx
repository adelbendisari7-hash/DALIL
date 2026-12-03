"use client";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError, type UserCar } from "@/lib/api";
import { t, locale, fmtDA, fmtKm } from "@/lib/i18n";
import Loading from "@/components/Logo";

export type FuelRise = { last: number; usual: number; pct: number };
type Fill = {
  id: number; done_on: string; km: number; liters: number; price: number | null; full: boolean; station: string | null;
  price_per_liter: number | null; l_per_100: number | null;
};
type Data = {
  fills: Fill[]; last: number | null; average: number | null; measures: number; rise: FuelRise | null;
  spent_12_months: number; liters_12_months: number;
};
type Draft = { done_on: string; km: string; liters: string; price: string; full: boolean; station: string };

const day = (iso: string) => new Date(iso).toLocaleDateString(locale());
const today = () => new Date().toISOString().slice(0, 10);
const num = (n: number, digits = 1) => n.toLocaleString(locale(), { maximumFractionDigits: digits });
export const lPer100 = (n: number) => t("fuel.lPer100", { n: num(n) });

function FillForm({ draft, onSave, onCancel }: {
  draft: Draft; onSave: (d: Draft) => Promise<string | null>; onCancel: () => void;
}) {
  const [d, setD] = useState(draft);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k: keyof Draft, v: string | boolean) => setD({ ...d, [k]: v });

  async function save(e: React.FormEvent) {
    e.preventDefault();
    if (!d.km || !d.liters) return setMsg(t("fuel.needKmLiters"));
    setBusy(true);
    const err = await onSave(d);
    setBusy(false);
    if (err !== null) setMsg(err);
  }

  return (
    <form className="car-form visit-form" onSubmit={save} noValidate>
      <label htmlFor="fuel-km">{t("fuel.km")}</label>
      <input id="fuel-km" inputMode="numeric" value={d.km} onChange={(e) => set("km", e.target.value.replace(/\D/g, ""))} />
      <label htmlFor="fuel-liters">{t("fuel.liters")}</label>
      <input id="fuel-liters" inputMode="decimal" value={d.liters}
        onChange={(e) => set("liters", e.target.value.replace(",", ".").replace(/[^\d.]/g, ""))} />
      <label className="check">
        <input type="checkbox" checked={d.full} onChange={(e) => set("full", e.target.checked)} />
        {t("fuel.full")}
      </label>
      <p className="help">{t("fuel.full.help")}</p>
      <label htmlFor="fuel-price">{t("fuel.price")}</label>
      <input id="fuel-price" inputMode="numeric" value={d.price} placeholder={t("carnet.price.placeholder")}
        onChange={(e) => set("price", e.target.value.replace(/\D/g, ""))} />
      <label htmlFor="fuel-date">{t("fuel.date")}</label>
      <input id="fuel-date" type="date" value={d.done_on} max={today()} onChange={(e) => set("done_on", e.target.value)} />
      <label htmlFor="fuel-station">{t("fuel.station")}</label>
      <input id="fuel-station" maxLength={120} value={d.station} onChange={(e) => set("station", e.target.value)} />
      {msg && <p className="err" role="alert">{msg}</p>}
      <div className="actions">
        <button className="btn" disabled={busy}>{t("fuel.save")}</button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>{t("account.cars.cancel")}</button>
      </div>
    </form>
  );
}

/** Pleins d'une voiture : consommation réelle (plein à plein), hausse anormale qui propose un diagnostic, dépense. */
export default function Fuel({ car, onChange }: { car: UserCar; onChange: () => void }) {
  const router = useRouter();
  const [data, setData] = useState<Data | null>(null);
  const [open, setOpen] = useState<Fill | "new" | null>(null);
  const [showAll, setShowAll] = useState(false);
  const [diagBusy, setDiagBusy] = useState(false);
  const [diagErr, setDiagErr] = useState("");

  const load = useCallback(() => {
    api<Data>(`/me/vehicles/${car.id}/fuel`).then(setData).catch(() => setData(null));
  }, [car.id]);
  useEffect(() => { load(); }, [load]);

  function saver(fill: Fill | null) {
    return async (d: Draft): Promise<string | null> => {
      try {
        const r = await api<Data>(fill ? `/me/vehicles/${car.id}/fuel/${fill.id}` : `/me/vehicles/${car.id}/fuel`, {
          method: fill ? "PUT" : "POST",
          json: { done_on: d.done_on || null, km: Number(d.km), liters: Number(d.liters), full: d.full,
                  price: d.price ? Number(d.price) : null, station: d.station.trim() || null },
        });
        setData(r);
        setOpen(null);
        onChange();
        return null;
      } catch (e) {
        return e instanceof ApiError && e.message ? e.message : t("common.error");
      }
    };
  }

  async function remove(f: Fill) {
    if (!window.confirm(t("fuel.remove.confirm"))) return;
    await api(`/me/vehicles/${car.id}/fuel/${f.id}`, { method: "DELETE" }).catch(() => undefined);
    load();
    onChange();
  }

  async function diagnose(r: FuelRise) {
    setDiagBusy(true);
    setDiagErr("");
    try {
      const s = await api<{ session_id: number }>("/diagnosis", {
        method: "POST",
        json: { text: t("fuel.diagText", { last: num(r.last), usual: num(r.usual) }), dtc_codes: [], warning_lights: [],
                user_vehicle_id: car.id, defer_llm: true },
      });
      router.push(`/diagnostic/${s.session_id}`);
    } catch (e) {
      setDiagErr(e instanceof ApiError && e.message ? e.message : t("common.error"));
      setDiagBusy(false);
    }
  }

  if (!data) return <Loading />;
  const lastKm = data.fills[0]?.km;
  const blank: Draft = { done_on: today(), km: "", liters: "", price: "", full: true, station: data.fills[0]?.station ?? "" };
  const fromFill = (f: Fill): Draft => ({ done_on: f.done_on, km: String(f.km), liters: String(f.liters),
    price: f.price != null ? String(Math.round(f.price)) : "", full: f.full, station: f.station ?? "" });
  const shown = showAll ? data.fills : data.fills.slice(0, 5);

  return (
    <div className="maintenance fuel">
      {data.rise && (
        <div className="notice fuel-rise" role="status">
          <p><strong>{t("fuel.rise.title", { pct: data.rise.pct })}</strong></p>
          <p>{t("fuel.rise.text", { last: lPer100(data.rise.last), usual: lPer100(data.rise.usual) })}</p>
          <div className="actions">
            <button type="button" className="btn" disabled={diagBusy} onClick={() => diagnose(data.rise!)}>{t("fuel.rise.diagnose")}</button>
          </div>
          {diagErr && <p className="err" role="alert">{diagErr}</p>}
        </div>
      )}
      {data.measures > 0 ? (
        <dl className="fuel-stats">
          <div><dt>{t("fuel.last")}</dt><dd>{lPer100(data.last!)}</dd></div>
          <div><dt>{t("fuel.average")}</dt><dd>{lPer100(data.average!)}</dd></div>
          {data.spent_12_months > 0 && <div><dt>{t("fuel.spent12")}</dt><dd>{fmtDA(data.spent_12_months)}</dd></div>}
        </dl>
      ) : (
        <p className="help">{t(data.fills.length ? "fuel.needSecond" : "fuel.empty")}</p>
      )}
      {open === "new" ? (
        <FillForm draft={blank} onSave={saver(null)} onCancel={() => setOpen(null)} />
      ) : (
        <div className="actions"><button type="button" className="btn" onClick={() => setOpen("new")}>{t("fuel.add")}</button></div>
      )}
      {lastKm != null && open === "new" && <p className="help">{t("fuel.lastKm", { km: fmtKm(lastKm) })}</p>}
      {data.fills.length > 0 && (
        <ol className="carnet-list">
          {shown.map((f) => (
            <li key={f.id} className="visit">
              {open !== "new" && open?.id === f.id ? (
                <FillForm draft={fromFill(f)} onSave={saver(f)} onCancel={() => setOpen(null)} />
              ) : (
                <>
                  <div className="status-head">
                    <strong>{t("fuel.fillLine", { liters: num(f.liters, 2), km: fmtKm(f.km) })}</strong>
                    <span className="meta">{day(f.done_on)}</span>
                  </div>
                  <span className="meta">
                    {[f.l_per_100 != null && lPer100(f.l_per_100), !f.full && t("fuel.partial"),
                      f.price != null && fmtDA(f.price),
                      f.price_per_liter != null && t("fuel.perLiter", { n: num(f.price_per_liter, 2) }), f.station]
                      .filter(Boolean).join(" · ")}
                  </span>
                  <div className="actions" style={{ marginTop: "0.3rem" }}>
                    <button type="button" className="chip" onClick={() => setOpen(f)}>{t("carnet.edit")}</button>
                    <button type="button" className="chip" onClick={() => remove(f)}
                      aria-label={t("fuel.removeFor", { date: day(f.done_on) })}>{t("carnet.remove")}</button>
                  </div>
                </>
              )}
            </li>
          ))}
        </ol>
      )}
      {data.fills.length > 5 && (
        <button type="button" className="btn btn-ghost" onClick={() => setShowAll(!showAll)}>
          {t(showAll ? "fuel.showLess" : "fuel.showAll", { n: data.fills.length })}
        </button>
      )}
      <p className="help">{t("fuel.how")}</p>
    </div>
  );
}
