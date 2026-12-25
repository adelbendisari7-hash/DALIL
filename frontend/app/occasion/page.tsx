"use client";
// « Vérifier une voiture d'occasion avant d'acheter » (05/12/2026), sans compte. Pour le modèle, l'année et le
// kilométrage annoncés : entretiens qui ont dû être faits (demander les factures), rappels du constructeur, et les
// points à regarder sur place, cochés un à un. Ce qui est coché reste sur le téléphone. Ce n'est pas une expertise.
import Link from "next/link";
import { useEffect, useState } from "react";
import Loading from "@/components/Logo";
import VehiclePicker from "@/components/VehiclePicker";
import { api, ApiError, store, type Vehicle } from "@/lib/api";
import { iso, fmtKm, t } from "@/lib/i18n";

type Item = { id: string; level: "grave" | "negocier"; text: string; why: string; tool?: "lights" | "sound" };
type Check = {
  vehicle: string | null; year: number | null; mileage_km: number | null;
  sections: { id: string; name: string; items: Item[] }[];
  maintenance: { item: string; name: string; why: string; every_km: number; times: number; important: boolean }[];
  recalls: { id: string; models: string; motif: string; date: string | null; url: string | null }[];
};
type Mark = "ok" | "bad";
type Saved = { query: Record<string, string>; marks: Record<string, Mark> };
const KEY = "dalil.occasion";

function load(): Saved | null {
  try { const v = store.read(KEY); return v ? (JSON.parse(v) as Saved) : null; } catch { return null; }
}

export default function UsedCarPage() {
  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [label, setLabel] = useState("");
  const [year, setYear] = useState("");
  const [km, setKm] = useState("");
  const [data, setData] = useState<Check | null>(null);
  const [marks, setMarks] = useState<Record<string, Mark>>({});
  const [query, setQuery] = useState<Record<string, string> | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function fetchCheck(q: Record<string, string>, m: Record<string, Mark>) {
    setBusy(true);
    setErr("");
    try {
      setData(await api<Check>(`/used-car/check?${new URLSearchParams(q)}`));
      setQuery(q);
      setMarks(m);
    } catch (e) {
      setErr(e instanceof ApiError && e.message ? e.message : t("common.error"));
    }
    setBusy(false);
  }

  // Vérification commencée sur ce téléphone : on la reprend où elle en était
  useEffect(() => {
    const s = load();
    if (s) fetchCheck(s.query, s.marks);
  }, []);
  useEffect(() => {
    if (query) store.write(KEY, JSON.stringify({ query, marks }));
  }, [query, marks]);

  function start(e: React.FormEvent) {
    e.preventDefault();
    const q: Record<string, string> = {};
    if (vehicle) q.variant_id = String(vehicle.variantId);
    else if (label.trim()) q.label = label.trim();
    if (vehicle?.year) q.year = String(vehicle.year);   // année choisie dans le sélecteur
    else if (/^\d{4}$/.test(year.trim())) q.year = year.trim();
    const n = km.replace(/\D/g, "");
    if (n) q.mileage_km = n;
    fetchCheck(q, {});
  }
  function restart() {
    store.write(KEY, null);
    setData(null);
    setQuery(null);
    setMarks({});
  }
  const mark = (id: string, m: Mark) => setMarks((cur) => {
    const next = { ...cur };
    if (next[id] === m) delete next[id];
    else next[id] = m;
    return next;
  });

  if (busy && !data) return <Loading />;

  if (!data) {
    return (
      <section>
        <h1>{t("used.title")}</h1>
        <p className="lead">{t("used.lead")}</p>
        <form className="card" onSubmit={start} noValidate>
          <VehiclePicker remember={false} onChange={setVehicle} />
          {!vehicle && (
            <>
              <label htmlFor="used-label">{t("used.label")} <span className="meta">({t("account.optional")})</span></label>
              <input id="used-label" maxLength={120} value={label} onChange={(e) => setLabel(e.target.value)} />
              <label htmlFor="used-year">{t("used.year")}</label>
              <input id="used-year" inputMode="numeric" maxLength={4} value={year} onChange={(e) => setYear(e.target.value)} />
            </>
          )}
          <label htmlFor="used-km">{t("used.km")}</label>
          <input id="used-km" inputMode="numeric" maxLength={9} value={km} onChange={(e) => setKm(e.target.value)} />
          {err && <p className="err" role="alert">{err}</p>}
          <div className="actions"><button className="btn btn-primary btn-block" disabled={busy}>{t("used.start")}</button></div>
        </form>
      </section>
    );
  }

  const items = data.sections.flatMap((s) => s.items);
  const bad = items.filter((i) => marks[i.id] === "bad");
  const grave = bad.filter((i) => i.level === "grave").length;
  const left = items.filter((i) => !marks[i.id]).length;
  const verdict = grave > 0 ? "grave" : bad.length > 0 ? "negocier" : left === 0 ? "ok" : "todo";

  return (
    <section className="used-car">
      <h1>{t("used.title")}</h1>
      <p className="vehicle-pill">
        {[data.vehicle, data.year, data.mileage_km != null ? fmtKm(data.mileage_km) : null].filter(Boolean).map(iso).join(" · ") || t("used.anyCar")}
      </p>

      <div className={`card used-verdict is-${verdict}`} role="status" aria-live="polite">
        <strong>{t(`used.verdict.${verdict}`, { n: verdict === "todo" ? left : bad.length })}</strong>
        {verdict === "grave" && <p className="help">{t("used.verdict.grave.help")}</p>}
      </div>

      {data.maintenance.length > 0 && (
        <div className="card">
          <h2 className="card-title">{t("used.maint.title")}</h2>
          <ul className="list">
            {data.maintenance.map((m) => (
              <li key={m.item} className={m.important ? "is-important" : undefined}>
                <span><strong>{m.name}</strong>{" "}
                  <span className="meta">{t("used.maint.every", { km: fmtKm(m.every_km), n: m.times })}</span>
                  {m.important && <span className="help"> {t("used.maint.important")}</span>}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {data.recalls.length > 0 && (
        <div className="card">
          <h2 className="card-title">{t("used.recalls", { n: data.recalls.length })}</h2>
          <p className="help">{t("used.recalls.help")}</p>
          <ul className="list">
            {data.recalls.slice(0, 5).map((r) => (
              <li key={r.id}><span>{r.motif}{r.url && <> · <a href={r.url} target="_blank" rel="noopener noreferrer">{t("used.recalls.open")}</a></>}</span></li>
            ))}
          </ul>
        </div>
      )}

      {data.sections.map((s) => (
        <div className="card used-section" key={s.id}>
          <h2 className="card-title">{s.name}</h2>
          <ul className="check-list">
            {s.items.map((it) => (
              <li key={it.id} className={`check-item is-${marks[it.id] ?? "none"}`}>
                <div className="check-text">
                  <strong>{it.text}</strong>
                  {it.level === "grave" && <span className="tag-grave">{t("used.grave")}</span>}
                  <span className="meta">{it.why}</span>
                  {it.tool && <Link href="/" className="check-tool">{t(`used.tool.${it.tool}`)}</Link>}
                </div>
                <div className="chips check-marks" role="group" aria-label={it.text}>
                  <button type="button" className="chip" aria-pressed={marks[it.id] === "ok"} onClick={() => mark(it.id, "ok")}>{t("used.ok")}</button>
                  <button type="button" className="chip chip-bad" aria-pressed={marks[it.id] === "bad"} onClick={() => mark(it.id, "bad")}>{t("used.bad")}</button>
                </div>
              </li>
            ))}
          </ul>
        </div>
      ))}

      <div className="card">
        <p><strong>{t("used.booklet")}</strong></p>
        <p className="help">{t("used.booklet.help")}</p>
        <Link href="/compte" className="btn btn-ghost">{t("used.booklet.link")}</Link>
      </div>
      <p className="notice">{t("used.disclaimer")}</p>
      <div className="actions"><button type="button" className="btn btn-ghost" onClick={restart}>{t("used.restart")}</button></div>
    </section>
  );
}
