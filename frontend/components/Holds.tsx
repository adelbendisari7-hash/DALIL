"use client";
import Link from "next/link";
import LoadError from "@/components/LoadError";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError, session } from "@/lib/api";
import { t, locale, fmtDA } from "@/lib/i18n";

type Status = "pending" | "confirmed" | "refused" | "cancelled" | "collected" | "no_show" | "expired";
export type Hold = {
  id: number; title: string; price: number | null; code: string; status: Status; until: string; created_at: string;
  product_id: number | null; shop?: { id: number; name: string; phone: string | null; is_demo: boolean }; client?: string; shop_id?: number;
};

const HOURS = [2, 4, 24];
const when = (iso: string) => new Date(iso).toLocaleString(locale(), { weekday: "short", hour: "2-digit", minute: "2-digit" });
const errText = (e: unknown) => (e instanceof ApiError && e.message ? e.message : t("common.error"));

/** Fiche d'un magasin : « Mettre de côté » sur un produit en stock, si le magasin répond sur DALIL. */
export function HoldButton({ productId, shopId }: { productId: number; shopId: number }) {
  const [open, setOpen] = useState(false);
  const [hours, setHours] = useState(4);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState<Hold | null>(null);
  const [error, setError] = useState("");

  if (!session.loggedIn()) {
    return <Link className="chip" href={`/connexion?next=/magasins/${shopId}`}>{t("holds.button")}</Link>;
  }
  if (done) {
    return (
      <p className="ok hold-done" role="status">
        {t("holds.sent", { code: done.code, until: when(done.until) })} <Link href="/demandes">{t("holds.follow")}</Link>
      </p>
    );
  }
  if (!open) return <button type="button" className="chip" onClick={() => setOpen(true)}>{t("holds.button")}</button>;

  async function send() {
    setBusy(true);
    setError("");
    try {
      setDone(await api<Hold>("/holds", { method: "POST", json: { product_id: productId, hours } }));
    } catch (e) {
      setError(errText(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="hold-form">
      <span className="label-like">{t("holds.howLong")}</span>
      <div className="chips">
        {HOURS.map((h) => (
          <button key={h} type="button" className="chip" aria-pressed={hours === h} onClick={() => setHours(h)}>{t(`holds.h${h}`)}</button>
        ))}
      </div>
      <div className="actions">
        <button type="button" className="btn" disabled={busy} onClick={send}>{t("holds.send")}</button>
        <button type="button" className="btn btn-ghost" onClick={() => setOpen(false)}>{t("account.cars.cancel")}</button>
      </div>
      <p className="help">{t("holds.help")}</p>
      {error && <p className="err" role="alert">{error}</p>}
    </div>
  );
}

/** Client (« Mes demandes ») : pièces demandées de côté, état, code de retrait, annulation. */
export function MyHolds() {
  const [list, setList] = useState<Hold[] | null>(null);
  const [failed, setFailed] = useState(false);
  const load = useCallback(() => {
    setFailed(false);
    api<Hold[]>("/me/holds").then(setList).catch(() => setFailed(true));
  }, []);
  useEffect(() => { load(); }, [load]);
  if (!list && failed) return <LoadError retry={load} />;
  if (!list || list.length === 0) return null;

  async function cancel(h: Hold) {
    if (!window.confirm(t("holds.cancel.confirm"))) return;
    await api(`/me/holds/${h.id}`, { method: "DELETE" }).catch(() => undefined);
    load();
  }
  return (
    <section className="acc-section" aria-labelledby="my-holds">
      <h2 id="my-holds">{t("holds.mine")}</h2>
      <ul className="list">
        {list.map((h) => (
          <li key={h.id} className={`hold is-${h.status}`}>
            <div style={{ width: "100%" }}>
              <div className="status-head">
                <strong>{h.title}</strong>
                <span className={`maint-pill hold-pill is-${h.status}`}>{t(`holds.status.${h.status}`)}</span>
              </div>
              <span className="meta">
                {[h.shop && <Link key="s" href={`/magasins/${h.shop.id}`}>{h.shop.name}</Link>, h.price != null && fmtDA(h.price)]
                  .filter(Boolean).reduce<React.ReactNode[]>((a, x, i) => (i ? [...a, " · ", x] : [x]), [])}
              </span>
              {(h.status === "pending" || h.status === "confirmed") && (
                <>
                  <p className="hold-code">{t("holds.code", { code: h.code })} · {t("holds.until", { until: when(h.until) })}</p>
                  <div className="actions">
                    {h.shop?.phone && <a className="btn btn-ghost" href={`tel:${h.shop.phone}`}>{t("roadside.call")}</a>}
                    <button type="button" className="chip" onClick={() => cancel(h)}>{t("holds.cancel")}</button>
                  </div>
                </>
              )}
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Magasin : demandes de mise de côté reçues ; confirmer ou refuser, puis « retirée » ou « pas venu ». */
export function ShopHolds({ shopId }: { shopId: number }) {
  const [list, setList] = useState<Hold[] | null>(null);
  const [error, setError] = useState("");
  const [failed, setFailed] = useState(false);
  const load = useCallback(() => {
    setFailed(false);
    api<Hold[]>(`/shops/${shopId}/holds`).then(setList).catch(() => setFailed(true));
  }, [shopId]);
  useEffect(() => { load(); }, [load]);

  async function act(h: Hold, action: "confirm" | "refuse" | "collected" | "no_show") {
    setError("");
    try {
      await api(`/shops/${shopId}/holds/${h.id}`, { method: "POST", json: { action } });
      window.dispatchEvent(new Event("dalil-alerts"));
    } catch (e) {
      setError(errText(e));
    }
    load();
  }
  if (!list) return failed ? <LoadError retry={load} /> : null;
  const active = list.filter((h) => h.status === "pending" || h.status === "confirmed");
  const past = list.filter((h) => h.status !== "pending" && h.status !== "confirmed").slice(0, 10);
  return (
    <section className="card shop-holds" aria-labelledby={`holds-${shopId}`}>
      <h2 id={`holds-${shopId}`}>{t("holds.shop.title")}</h2>
      {list.length === 0 && <p className="help">{t("holds.shop.empty")}</p>}
      {error && <p className="err" role="alert">{error}</p>}
      <ul className="list">
        {active.map((h) => (
          <li key={h.id} className={`hold is-${h.status}`}>
            <div style={{ width: "100%" }}>
              <div className="status-head">
                <strong>{h.title}</strong>
                <span className={`maint-pill hold-pill is-${h.status}`}>{t(`holds.status.${h.status}`)}</span>
              </div>
              <span className="meta">{t("holds.shop.line", { client: h.client ?? "", code: h.code, until: when(h.until) })}</span>
              <div className="actions">
                {h.status === "pending" ? (
                  <>
                    <button type="button" className="btn" onClick={() => act(h, "confirm")}>{t("holds.shop.confirm")}</button>
                    <button type="button" className="btn btn-ghost" onClick={() => act(h, "refuse")}>{t("holds.shop.refuse")}</button>
                  </>
                ) : (
                  <>
                    <button type="button" className="btn" onClick={() => act(h, "collected")}>{t("holds.shop.collected")}</button>
                    <button type="button" className="btn btn-ghost" onClick={() => act(h, "no_show")}>{t("holds.shop.noShow")}</button>
                  </>
                )}
              </div>
            </div>
          </li>
        ))}
      </ul>
      {past.length > 0 && (
        <details>
          <summary>{t("holds.shop.past")}</summary>
          <ul className="list">
            {past.map((h) => (
              <li key={h.id}><span>{h.title} · {h.client} · <span className="meta">{t(`holds.status.${h.status}`)}</span></span></li>
            ))}
          </ul>
        </details>
      )}
    </section>
  );
}
