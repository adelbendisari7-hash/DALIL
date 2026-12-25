"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import LoadError from "@/components/LoadError";
import VerificationQueue from "@/components/VerificationQueue";
import { api, ApiError, session } from "@/lib/api";
import { iso, locale, t } from "@/lib/i18n";
import AdminRatings from "@/components/AdminRatings";

type Shop = { id: number; name: string; phone: string | null; commune: string | null; status: string; source: string; is_demo: boolean; owner_user_id: number | null };
type Metrics = {
  shops: { total: number; by_status: Record<string, number>; demo: number; with_owner: number };
  products: number; users: number;
  diagnoses: { total: number; last_30_days: number; by_status: Record<string, number> };
  contacts: { total: number; whatsapp: number; call: number };
  feedback: { part_found_rate: number | null; part_found_n: number; diagnosis_correct_rate: number | null; diagnosis_n: number };
  part_requests: number;
  top_contacted_parts: { part: string; count: number }[];
  top_diagnosed_vehicles: { vehicle: string; count: number }[];
  requested_missing_vehicles: { vehicle: string; count: number }[];
};
type PlateReport = {
  id: number; plate: string; message: string | null; created_at: string;
  reporter: { name: string | null; phone: string } | null; holder: { name: string | null; phone: string; since: string } | null;
};
type Tab = "verify" | "pending" | "verified" | "metrics" | "import" | "plates" | "ratings" | "security";
type SecEvent = { id: number; kind: string; label: string; client: string | null; user_id: number | null; detail: string | null; created_at: string };
type SecReport = { last_24h: { kind: string; label: string; count: number }[]; alerts: { kind: string; label: string; count: number }[]; events: SecEvent[] };

const SHOP_COLUMNS = "\u2068name, phone, whatsapp, commune, lat, lng, address, hours, brands, categories, parts_origin, sale_mode, osm_id\u2069";
const SOURCES: Record<string, string> = { terrain: "admin.source.terrain", osm: "admin.source.osm", declared: "admin.source.declared" };
const STATUSES: Record<string, string> = { ok: "admin.m.status.ok", clarify: "admin.m.status.clarify", unknown: "admin.m.status.unknown" };
const statusName = (k: string) => (STATUSES[k] ? t(STATUSES[k]) : k);
const pct = (x: number | null) => (x == null ? "–" : `${Math.round(x * 100)} %`);

export default function Admin() {
  const [allowed, setAllowed] = useState<boolean | null>(null);
  const [tab, setTab] = useState<Tab>("verify");
  const [shops, setShops] = useState<Shop[]>([]);
  const [stale, setStale] = useState<Shop[]>([]);
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [plates, setPlates] = useState<PlateReport[]>([]);
  const [resetPhone, setResetPhone] = useState("");
  const [resetMsg, setResetMsg] = useState("");
  const [msg, setMsg] = useState("");
  const [source, setSource] = useState("terrain");
  const [sec, setSec] = useState<SecReport | null>(null);
  // Administration sans double authentification (exigée en production) : on dit quoi faire au lieu d'une page vide
  const [mfa, setMfa] = useState("");

  useEffect(() => setAllowed(session.user()?.role === "admin"), []);
  useEffect(() => {
    if (!allowed) return;
    api("/admin/security", { background: true }).catch((e) => {
      if (e instanceof ApiError && (e.code === "2fa_setup_required" || e.code === "2fa_required")) setMfa(e.message);
    });
  }, [allowed]);

  const [failed, setFailed] = useState(false);
  const load = useCallback(async () => {
    setFailed(false);
    const fail = <T,>(empty: T) => () => { setFailed(true); return empty; };
    if (tab === "pending" || tab === "verified") {
      const st = tab === "pending" ? "draft" : "verified";
      setShops(await api<Shop[]>(`/admin/shops?status=${st}`).catch(fail([])));
      if (tab === "verified") setStale(await api<Shop[]>("/admin/stale").catch(fail([])));
    }
    if (tab === "metrics") setMetrics(await api<Metrics>("/admin/metrics").catch(fail(null)));
    if (tab === "plates") setPlates(await api<PlateReport[]>("/admin/plate-reports").catch(fail([])));
    if (tab === "security") setSec(await api<SecReport>("/admin/security").catch(fail(null)));
  }, [tab]);

  async function resetPassword(e: React.FormEvent) {
    e.preventDefault();
    try {
      const r = await api<{ name: string | null; temporary_password: string }>("/admin/users/reset-password", { method: "POST", json: { phone: resetPhone } });
      setResetMsg(t("admin.reset.done", { name: r.name ?? resetPhone, password: r.temporary_password }));
    } catch (err) {
      setResetMsg(err instanceof ApiError && err.message ? err.message : t("common.error"));
    }
  }

  async function resolvePlate(id: number, action: "release" | "reject") {
    await api(`/admin/plate-reports/${id}/${action}`, { method: "POST" }).catch(() => undefined);
    load();
  }

  useEffect(() => { if (allowed) load(); }, [allowed, load]);

  async function act(id: number, action: "verify" | "reject") {
    await api(`/admin/shops/${id}/${action}`, { method: "POST" }).catch(() => undefined);
    load();
  }

  async function upload(path: string, e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    if (!f) return;
    const fd = new FormData();
    fd.append("file", f);
    try {
      const r = await api<{ created: number; updated?: number; errors: { line: number; error: string }[] }>(path, { method: "POST", body: fd });
      setMsg([t("admin.create.result", { created: r.created }), r.updated != null && t("admin.import.updated", { n: r.updated }),
        t("admin.errors", { n: r.errors.length }),
        ...r.errors.slice(0, 5).map((x) => t("admin.line", { n: x.line, error: x.error }))].filter(Boolean).map(iso).join(" · "));
    } catch (err) {
      setMsg(err instanceof ApiError && err.message ? err.message : t("common.error"));
    }
    e.target.value = "";
  }

  if (allowed === null) return null;
  if (!allowed) return <p>{t("admin.forbidden")} <Link href="/connexion?next=/admin">{t("nav.login")}</Link></p>;

  if (mfa) return <section><h1>{t("admin.title")}</h1><p className="notice">{mfa}</p><Link className="btn" href="/compte">{t("nav.account")}</Link></section>;

  return (
    <section>
      <h1>{t("admin.title")}</h1>
      <Link className="btn btn-primary" href="/admin/terrain">{t("admin.field")}</Link>
      <div className="tabs" role="tablist">
        {(["verify", "pending", "verified", "metrics", "import", "plates", "ratings", "security"] as Tab[]).map((k) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => { setTab(k); setMsg(""); }}>{t(`admin.tab.${k}`)}</button>
        ))}
      </div>

      {failed && <LoadError retry={load} />}
      {!failed && (tab === "pending" || tab === "verified") && (
        <>
          {shops.length === 0 && <p>{t("admin.empty")}</p>}
          <ul className="list">
            {shops.map((s) => (
              <li key={s.id}>
                <span>
                  <Link href={`/magasins/${s.id}`}><bdi>{s.name}</bdi></Link>
                  {s.is_demo && <span className="tag-demo">{t("shops.demo.tag")}</span>}
                  <br />
                  <span className="meta">{[s.phone, s.commune, t(SOURCES[s.source] ?? s.source)].filter(Boolean).map(iso).join(", ")}</span>
                </span>
                {tab === "pending" && (
                  <span className="actions" style={{ marginTop: 0 }}>
                    <button className="btn" onClick={() => act(s.id, "verify")}>{t("admin.verify")}</button>
                    <button className="btn btn-ghost" onClick={() => act(s.id, "reject")}>{t("admin.reject")}</button>
                  </span>
                )}
              </li>
            ))}
          </ul>
          {tab === "verified" && stale.length > 0 && (
            <>
              <h3 className="section">{t("admin.stale")}</h3>
              <ul className="list">{stale.map((s) => <li key={s.id}><bdi>{s.name}</bdi></li>)}</ul>
            </>
          )}
        </>
      )}

      {tab === "metrics" && metrics && (
        <>
          <div className="stats">
            <div><strong>{metrics.shops.total}</strong><span>{t("admin.m.shops", { n: metrics.shops.total, demo: metrics.shops.demo })}</span></div>
            <div><strong>{metrics.shops.with_owner}</strong><span>{t("admin.m.owners", { n: metrics.shops.with_owner })}</span></div>
            <div><strong>{metrics.products}</strong><span>{t("admin.m.products", { n: metrics.products })}</span></div>
            <div><strong>{metrics.diagnoses.total}</strong><span>{t("admin.m.diagnoses", { n: metrics.diagnoses.total, month: metrics.diagnoses.last_30_days })}</span></div>
            <div><strong>{metrics.contacts.total}</strong><span>{t("admin.m.contacts", { n: metrics.contacts.total, wa: metrics.contacts.whatsapp })}</span></div>
            <div><strong>{pct(metrics.feedback.part_found_rate)}</strong><span>{t("admin.m.found", { n: metrics.feedback.part_found_n })}</span></div>
            <div><strong>{pct(metrics.feedback.diagnosis_correct_rate)}</strong><span>{t("admin.m.correct", { n: metrics.feedback.diagnosis_n })}</span></div>
            <div><strong>{metrics.part_requests}</strong><span>{t("admin.m.requests", { n: metrics.part_requests })}</span></div>
          </div>
          <h3>{t("admin.m.byStatus")}</h3>
          <ul className="list">
            {Object.entries(metrics.diagnoses.by_status).map(([k, n]) => <li key={k}><span>{statusName(k)}</span><span>{n}</span></li>)}
          </ul>
          <h3 className="section">{t("admin.m.topParts")}</h3>
          <ul className="list">
            {metrics.top_contacted_parts.map((p) => <li key={p.part}><span>{p.part}</span><span>{p.count}</span></li>)}
          </ul>
          <h3 className="section">{t("admin.metrics.topVehicles")}</h3>
          <ul className="list">
            {metrics.top_diagnosed_vehicles.map((v) => <li key={v.vehicle}><span>{v.vehicle}</span><span>{v.count}</span></li>)}
          </ul>
          <h3 className="section">{t("admin.metrics.missingVehicles")}</h3>
          <p className="help">{t("admin.metrics.missingVehicles.help")}</p>
          <ul className="list">
            {metrics.requested_missing_vehicles.map((v) => <li key={v.vehicle}><span>{v.vehicle}</span><span>{v.count}</span></li>)}
          </ul>
        </>
      )}

      {tab === "verify" && <VerificationQueue />}
      {tab === "ratings" && <AdminRatings />}

      {tab === "security" && sec && (
        <>
          <p className="help">{t("admin.security.help")}</p>
          {sec.alerts.length > 0 && (
            <ul className="list">
              {sec.alerts.map((a) => <li key={a.kind} className="err" role="alert"><strong>{a.label}</strong> : {a.count}</li>)}
            </ul>
          )}
          <h2>{t("admin.security.day")}</h2>
          {sec.last_24h.length === 0 ? <p className="meta">{t("admin.security.none")}</p> : (
            <ul className="list">{sec.last_24h.map((k) => <li key={k.kind}>{k.label} : <strong>{k.count}</strong></li>)}</ul>
          )}
          <h2>{t("admin.security.events")}</h2>
          <ul className="list">
            {sec.events.map((e) => (
              <li key={e.id}>
                <strong>{e.label}</strong> <span className="meta">{new Date(e.created_at).toLocaleString(locale(), { dateStyle: "short", timeStyle: "short" })}</span>
                <span className="meta">{[e.user_id ? `#${e.user_id}` : null, e.client, e.detail].filter(Boolean).map(iso).join(" · ")}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      {!failed && tab === "plates" && (
        <>
          <h2>{t("admin.reset")}</h2>
          <p className="help">{t("admin.reset.help")}</p>
          <form onSubmit={resetPassword} className="actions" style={{ alignItems: "flex-end" }}>
            <div style={{ flex: "1 1 12rem" }}>
              <label htmlFor="reset-phone">{t("admin.reset.phone")}</label>
              <input id="reset-phone" type="tel" value={resetPhone} onChange={(e) => setResetPhone(e.target.value)} />
            </div>
            <button className="btn" disabled={!resetPhone.trim()}>{t("admin.reset.button")}</button>
          </form>
          {resetMsg && <p className="notice" role="status">{resetMsg}</p>}
          <h2 className="section">{t("admin.plates")}</h2>
          {plates.length === 0 && <p className="help">{t("admin.plates.empty")}</p>}
          <ul className="list">
            {plates.map((p) => (
              <li key={p.id}>
                <span>
                  <span className="plate">{p.plate}</span>
                  <br />
                  <span className="meta">
                    {t("admin.plates.holder")} : {p.holder ? `${p.holder.name ?? "?"} (${p.holder.phone})` : "—"} ·{" "}
                    {t("admin.plates.reporter")} : {p.reporter ? `${p.reporter.name ?? "?"} (${p.reporter.phone})` : "—"}
                  </span>
                  {p.message && <><br />« {p.message} »</>}
                </span>
                <span className="actions" style={{ marginTop: 0 }}>
                  <button className="btn" onClick={() => resolvePlate(p.id, "release")}>{t("admin.plates.release")}</button>
                  <button className="btn btn-ghost" onClick={() => resolvePlate(p.id, "reject")}>{t("admin.plates.reject")}</button>
                </span>
              </li>
            ))}
          </ul>
        </>
      )}

      {tab === "import" && (
        <>
          <label htmlFor="imp-src">{t("admin.import.source")}</label>
          <select id="imp-src" value={source} onChange={(e) => setSource(e.target.value)} style={{ maxWidth: "16rem" }}>
            <option value="terrain">{t("admin.source.terrain")}</option>
            <option value="osm">{t("admin.source.osm")}</option>
            <option value="declared">{t("admin.source.declared")}</option>
          </select>
          <label htmlFor="imp-shops">{t("admin.import.shops")}</label>
          <input id="imp-shops" type="file" accept=".csv,.xlsx" onChange={(e) => upload(`/admin/shops/import?source=${source}`, e)} />
          <p className="help">{t("admin.import.columns", { list: SHOP_COLUMNS })} {t("admin.import.lists")}</p>
          <label htmlFor="imp-refs">{t("admin.import.refs")}</label>
          <input id="imp-refs" type="file" accept=".csv,.xlsx" onChange={(e) => upload("/admin/part-references/import", e)} />
          <p className="help">{t("admin.import.columns", { list: iso("famille, vehicule, reference, marque_piece, source") })}</p>
          {msg && <p className="help" role="status">{msg}</p>}
        </>
      )}
    </section>
  );
}
