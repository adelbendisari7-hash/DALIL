"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import ShopForm, { cleanShop, type ShopFormValue } from "@/components/ShopForm";
import ShopCatalog from "@/components/ShopCatalog";
import ShopStats from "@/components/ShopStats";
import ShopTeam from "@/components/ShopTeam";
import ShopWizard from "@/components/ShopWizard";
import { photoForm, shrinkPhoto } from "@/lib/photo";
import type { Opening } from "@/components/HoursPicker";
import { api, ApiError, session, type User } from "@/lib/api";
import { t, locale } from "@/lib/i18n";
import ShopWeekly from "@/components/ShopWeekly";
import { ShopHolds } from "@/components/Holds";
import Loading from "@/components/Logo";
import LoadError from "@/components/LoadError";
import { parsePrice } from "@/lib/price";
import ShopRatingsStaff from "@/components/ShopRatingsStaff";

type Shop = Omit<ShopFormValue, "opening"> & {
  id: number; status: string; verified: boolean; photo_url: string | null;
  my_role: "manager" | "employee"; my_permissions: string[]; verified_at: string | null; reject_reason: string | null;
  opening: Opening | null; closed_until: string | null; closed_note: string | null;
  open_status: { open: boolean; label: string } | null;
  brands: { brand_id: number; confirmed_at: string | null }[]; categories: { category_id: number; confirmed_at: string | null }[];
};
type Inbox = { request_id: number; shop_id: number; part: string; vehicle: string | null; available: boolean | null;
  photo_url?: string | null; from_garage?: string | null };
type Claim = { id: number; status: string; reason: string | null; shop: { id: number; name: string; commune: string | null } | null };

const errMsg = (e: unknown) => (e instanceof ApiError && e.message ? e.message : t("common.error"));
const RECONFIRM_DAYS = 150;   // un mois avant les six mois de la règle de fraîcheur

export default function ShopSpace() {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  const [shops, setShops] = useState<Shop[] | null>(null);
  const [claims, setClaims] = useState<Claim[]>([]);
  const [note, setNote] = useState("");
  const [failed, setFailed] = useState(false);

  const load = useCallback(async () => {
    const u = session.user();
    setUser(u);
    setReady(true);
    if (!u) return;
    setFailed(false);
    try {   // une panne n'est jamais « pas encore de magasin » : l'inscription serait proposée une seconde fois
      const [mine, asked] = await Promise.all([api<Shop[]>("/shops/mine"), api<Claim[]>("/shops/claims/mine")]);
      setShops(mine);
      setClaims(asked);
    } catch {
      setFailed(true);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  async function becomeOwner() {
    const u = session.user();
    // Un mécanicien garde son compte : il inscrit son garage avec (05/12/2026)
    if (u && u.role !== "shop_owner" && u.role !== "admin" && u.role !== "mechanic") {
      const r = await api<{ token: string; user: User }>("/auth/me", { method: "PATCH", json: { role: "shop_owner" } });
      session.save(r.token, r.user);
    }
  }

  if (!ready) return <Loading />;
  if (!user) {
    return (
      <section>
        <h1>{t("shop.title")}</h1>
        <p className="lead">{t("shop.lead")}</p>
        <div className="card">
          <p>{t("shop.loginFirst")}</p>
          <div className="actions">
            <Link className="btn btn-primary" href="/connexion?inscription=1&next=/espace-magasin">{t("login.tab.register")}</Link>
            <Link className="btn btn-ghost" href="/connexion?next=/espace-magasin">{t("nav.login")}</Link>
          </div>
        </div>
      </section>
    );
  }
  if (shops === null) return failed ? <section><h1>{t("shop.title")}</h1><LoadError retry={load} /></section> : <Loading />;

  const pending = claims.filter((c) => c.status === "pending");
  return (
    <section>
      <h1>{t("shop.title")}</h1>
      {note && <p className="notice" role="status">{note}</p>}
      {claims.filter((c) => c.status !== "accepted").map((c) => (
        <div key={c.id} className={`card status-card ${c.status === "rejected" ? "is-rejected" : "is-pending"}`}>
          <strong>{c.shop?.name}</strong>
          <p className="help" style={{ marginTop: "0.25rem" }}>
            {c.status === "pending" ? t("shop.claim.pending") : `${t("shop.claim.rejected")}${c.reason ? ` : ${c.reason}` : ""}`}
          </p>
        </div>
      ))}
      {shops.length === 0 ? (
        pending.length === 0 && (
          <>
            <p className="lead">{t("shop.lead")}</p>
            <ShopWizard defaultPhone={user.phone} becomeOwner={becomeOwner} garage={user.role === "mechanic"}
              onDone={(msg) => { setNote(msg ?? ""); load(); }} />
          </>
        )
      ) : (
        shops.map((s) => <ShopAdmin key={s.id} shop={s} onChange={load} />)
      )}
    </section>
  );
}

/** En-tête de la gestion du magasin : statut (vérification, refus et motif, badge), fermeture exceptionnelle,
 * reconfirmation des informations, affiche à imprimer. */
function ShopStatus({ shop, onChange, canEdit }: { shop: Shop; onChange: () => void; canEdit: boolean }) {
  const [closing, setClosing] = useState(false);
  const [until, setUntil] = useState("");
  const [why, setWhy] = useState("");
  const [msg, setMsg] = useState("");
  const oldest = Math.min(...[...shop.brands, ...shop.categories].map((l) => (l.confirmed_at ? Date.parse(l.confirmed_at) : Date.now())));
  const stale = Number.isFinite(oldest) && Date.now() - oldest > RECONFIRM_DAYS * 86_400_000;

  async function patch(json: Record<string, unknown>) {
    try {
      await api(`/shops/${shop.id}`, { method: "PATCH", json });
      setClosing(false);
      onChange();
    } catch (e) { setMsg(errMsg(e)); }
  }

  return (
    <div className={`card status-card is-${shop.status}`}>
      <div className="status-head">
        <h2 className="card-title" style={{ margin: 0 }}><bdi>{shop.name}</bdi></h2>
        {shop.verified && <span className="badge-verified">{t("shop.verified")}</span>}
      </div>
      <p className="help">
        {shop.status === "draft" && t("shop.status.draft")}
        {shop.status === "rejected" && `${t("shop.status.rejected")}${shop.reject_reason ? ` ${t("shop.status.reason")} : ${shop.reject_reason}` : ""}`}
        {shop.verified && shop.verified_at && t("shop.verifiedOn", { date: new Date(shop.verified_at).toLocaleDateString(locale()) })}
      </p>
      {shop.open_status && <p className={`open-pill ${shop.open_status.open ? "is-open" : ""}`}>{shop.open_status.label}</p>}
      {stale && canEdit && (
        <div className="notice">
          {t("shop.reconfirm.text")}{" "}
          <button type="button" className="btn btn-ghost" onClick={async () => { await api(`/shops/${shop.id}/reconfirm`, { method: "POST" }).catch(() => undefined); onChange(); }}>
            {t("shop.reconfirm.button")}
          </button>
        </div>
      )}
      {canEdit && <div className="actions">
        {shop.closed_until ? (
          <button type="button" className="btn btn-ghost" onClick={() => patch({ closed_until: null })}>{t("shop.closed.reopen")}</button>
        ) : (
          <button type="button" className="btn btn-ghost" onClick={() => setClosing(!closing)}>{t("shop.closed.button")}</button>
        )}
        {shop.verified && <Link className="btn btn-ghost" href={`/espace-magasin/affiche?magasin=${shop.id}`}>{t("shop.poster.button")}</Link>}
      </div>}
      {closing && (
        <div className="car-form">
          <div className="row">
            <div>
              <label htmlFor="cl-until">{t("shop.closed.until")}</label>
              <input id="cl-until" type="date" value={until} onChange={(e) => setUntil(e.target.value)} />
            </div>
            <div>
              <label htmlFor="cl-why">{t("shop.closed.why")}</label>
              <input id="cl-why" maxLength={120} placeholder={t("shop.closed.why.placeholder")} value={why} onChange={(e) => setWhy(e.target.value)} />
            </div>
          </div>
          <div className="actions">
            <button type="button" className="btn" disabled={!until} onClick={() => patch({ closed_until: until, closed_note: why || null })}>{t("shop.closed.save")}</button>
          </div>
        </div>
      )}
      {msg && <p className="err" role="alert">{msg}</p>}
    </div>
  );
}

/** « Disponible » : le prix, facultatif, puis l'envoi. « Annuler » n'envoie rien. */
function AnswerPrice({ onSend, onCancel }: { onSend: (price: number | null) => Promise<void>; onCancel: () => void }) {
  const [raw, setRaw] = useState("");
  const [bad, setBad] = useState(false);
  const [busy, setBusy] = useState(false);
  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const price = parsePrice(raw);
    if (price === undefined) return setBad(true);
    setBusy(true);
    await onSend(price);
    setBusy(false);
  }
  return (
    <form className="answer-form" onSubmit={submit} noValidate>
      <label htmlFor="answer-price">{t("shop.inbox.price")}</label>
      <input id="answer-price" inputMode="decimal" autoComplete="off" autoFocus maxLength={20} value={raw}
        aria-invalid={bad} onChange={(e) => { setRaw(e.target.value); setBad(false); }} />
      {bad && <p className="err" role="alert">{t("shop.inbox.price.bad")}</p>}
      <div className="actions">
        <button className="btn" disabled={busy}>{t("shop.inbox.price.send")}</button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>{t("common.cancel")}</button>
      </div>
    </form>
  );
}

function ShopAdmin({ shop, onChange }: { shop: Shop; onChange: () => void }) {
  type Tab = "inbox" | "catalog" | "stats" | "ratings" | "profile" | "team";
  const can = (p: string) => shop.my_permissions.includes(p);
  const manager = shop.my_role === "manager";
  const tabs = ([
    can("requests") && "inbox", (can("products") || can("prices") || can("products_delete")) && "catalog",
    can("stats") && "stats", can("profile") && "ratings", can("profile") && "profile", manager && "team",
  ].filter(Boolean)) as Tab[];
  const [tab, setTab] = useState<Tab>(tabs[0] ?? "inbox");
  const [count, setCount] = useState<number | null>(null);
  const [inbox, setInbox] = useState<Inbox[] | null>(null);
  const [inboxFailed, setInboxFailed] = useState(false);
  const [pricing, setPricing] = useState<number | null>(null);   // demande à laquelle on répond « Disponible »
  const [answerErr, setAnswerErr] = useState<{ id: number; text: string } | null>(null);
  const [msg, setMsg] = useState("");

  const reloadInbox = useCallback(() => {
    setInboxFailed(false);
    api<Inbox[]>("/part-requests/inbox").then((r) => setInbox(r.filter((x) => x.shop_id === shop.id))).catch(() => setInboxFailed(true));
  }, [shop.id]);
  useEffect(() => {
    reloadInbox();
    api<{ id: number }[]>(`/shops/${shop.id}/products`).then((p) => setCount(p.length)).catch(() => undefined);
  }, [reloadInbox, shop.id]);

  async function respond(requestId: number, available: boolean, price: number | null = null) {
    setAnswerErr(null);
    try {
      await api(`/part-requests/${requestId}/responses?shop_id=${shop.id}`, { method: "POST", json: { available, price } });
      setPricing(null);
      reloadInbox();
    } catch (e) { setAnswerErr({ id: requestId, text: errMsg(e) }); }   // rien n'est parti : la demande reste à traiter
  }

  async function saveProfile(v: ShopFormValue) {
    try {
      await api(`/shops/${shop.id}`, { method: "PATCH", json: cleanShop(v) });
      setMsg(t("shop.saved"));
      onChange();
    } catch (err) { setMsg(errMsg(err)); }
  }

  async function storefront(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (!f) return;
    try {
      const b = await shrinkPhoto(f);
      await api(`/shops/${shop.id}/photo`, { method: "POST", body: photoForm(b) });
      onChange();
    } catch (err) { setMsg(err instanceof ApiError ? errMsg(err) : t("shop.photo.unreadable")); }
  }

  const waiting = (inbox ?? []).filter((r) => r.available === null).length;
  return (
    <div>
      <ShopStatus shop={shop} onChange={onChange} canEdit={can("profile")} />
      {!manager && <p className="help">{t("team.youAreEmployee")}</p>}
      {/* « Votre semaine » : pas dans l'onglet Statistiques, qui montre déjà les mêmes chiffres sur 30 jours */}
      {can("stats") && tab !== "stats" && <ShopWeekly shopId={shop.id} go={(k) => { if (tabs.includes(k)) setTab(k); }} />}
      <div className="tabs" role="tablist">
        {tabs.map((k) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)}>
            {k === "inbox" ? `${t("shop.inbox")}${waiting ? ` (${waiting})` : ""}`
              : k === "catalog" ? `${t("shop.products")}${count != null ? ` (${count})` : ""}`
              : k === "team" ? t("team.tab") : k === "stats" ? t("stats.tab") : k === "ratings" ? t("rating.tab") : t("shop.profile")}
          </button>
        ))}
      </div>
      {msg && <p className="help" role="status">{msg}</p>}

      {tab === "inbox" && <ShopHolds shopId={shop.id} />}
      {tab === "inbox" && !inbox && (inboxFailed ? <LoadError retry={reloadInbox} /> : <Loading />)}
      {tab === "inbox" && inbox && (inbox.length ? (
        <div className="card">
          <ul className="list">
            {inbox.map((r) => (
              <li key={r.request_id}>
                <span className="inbox-main">
                  {r.photo_url && (
                    <a href={r.photo_url} target="_blank" rel="noopener noreferrer" aria-label={t("shop.inbox.photo", { part: r.part })}>
                      <img src={r.photo_url} alt="" className="thumb" loading="lazy" />
                    </a>
                  )}
                  <span><strong>{r.part}</strong>{r.vehicle ? `, ${r.vehicle}` : ""}
                    {r.from_garage && <><br /><span className="meta">{t("shop.inbox.garage", { name: r.from_garage })}</span></>}</span>
                </span>
                {answerErr?.id === r.request_id && <span className="err" role="alert">{answerErr.text}</span>}
                {r.available === null && pricing === r.request_id ? (
                  <AnswerPrice onSend={(p) => respond(r.request_id, true, p)} onCancel={() => { setPricing(null); setAnswerErr(null); }} />
                ) : r.available === null ? (
                  <span className="actions" style={{ marginTop: 0 }}>
                    <button className="btn" onClick={() => { setPricing(r.request_id); setAnswerErr(null); }}>{t("shop.inbox.available")}</button>
                    <button className="btn btn-ghost" onClick={() => respond(r.request_id, false)}>{t("shop.inbox.unavailable")}</button>
                  </span>
                ) : <span className="meta">{t("shop.inbox.answered")}</span>}
              </li>
            ))}
          </ul>
        </div>
      ) : <p className="help">{t("shop.inbox.empty")}</p>)}

      {tab === "catalog" && <ShopCatalog shopId={shop.id} onCount={setCount} perms={shop.my_permissions} />}
      {tab === "team" && manager && <ShopTeam shopId={shop.id} onTransferred={onChange} />}
      {tab === "ratings" && <ShopRatingsStaff shopId={shop.id} />}
      {tab === "stats" && <ShopStats shopId={shop.id} onEditProfile={can("profile") ? () => setTab("profile") : undefined}
        onCatalog={can("products") ? () => setTab("catalog") : undefined} />}

      {tab === "profile" && (
        <>
          <div className="card">
            <h2 className="card-title">{t("shop.storefront.title")}</h2>
            <p className="help" style={{ marginTop: 0 }}>{t("shop.storefront.help")}</p>
            <div className="photo-row">
              {shop.photo_url && <img src={shop.photo_url} alt={t("shop.storefront.title")} className="storefront" />}
              <label className="btn btn-ghost photo-button">
                {shop.photo_url ? t("shop.photo.change") : t("shop.storefront.add")}
                <input type="file" accept="image/*" capture="environment" onChange={storefront} hidden />
              </label>
            </div>
          </div>
          <div className="card">
            <ShopForm
              showPhone
              initial={{ ...shop, landmark: shop.landmark ?? "", brand_ids: shop.brands.map((b) => b.brand_id), category_ids: shop.categories.map((c) => c.category_id) }}
              submitLabel={t("shop.save")}
              onSubmit={saveProfile}
            />
          </div>
        </>
      )}
    </div>
  );
}
