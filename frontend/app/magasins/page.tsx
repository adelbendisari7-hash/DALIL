"use client";
import dynamic from "next/dynamic";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useState } from "react";
import AllShops from "@/components/AllShops";
import PriceFollow from "@/components/PriceFollow";
import PriceHistory from "@/components/PriceHistory";
import ShopContact from "@/components/ShopContact";
import LocationAsk from "@/components/LocationAsk";
import WilayaLine from "@/components/WilayaLine";
import { useMyWilaya } from "@/lib/territoire";
import { api, ApiError, lastDiagnosis, requestStore, vehicleStore } from "@/lib/api";
import { getLang, iso, t, locale, fmtDA, fmtKm } from "@/lib/i18n";
import { useMyPosition } from "@/lib/position";
import { photoForm, shrinkPhoto } from "@/lib/photo";
import Loading from "@/components/Logo";
import { StarsShow } from "@/components/Stars";
import { jobStore } from "@/lib/mechanic";

const ShopMap = dynamic(() => import("@/components/ShopMap"), { ssr: false });


type Rec = {
  id: number; name: string; lat: number | null; lng: number | null; commune: string | null;
  phone: string | null; whatsapp: string | null; hours: string | null; is_demo: boolean;
  score: number; reasons: string[]; stale: boolean; distance_km: number | null;
  verified: boolean; landmark: string | null; open_status: { open: boolean; label: string } | null; fast_reply?: boolean; rating?: { avg: number; count: number } | null;
  offer: Offer | null; in_stock?: boolean;
};
type Offer = { title: string; price: number; condition: string; oem_ref: string | null; compatible: boolean | null;
  count: number; confirmed_days: number | null };

function Shops() {
  const sp = useSearchParams();
  const categoryId = Number(sp.get("category"));
  // Nom de la pièce dans la langue de l'interface (celui de l'adresse est celui de la page d'où l'on vient)
  const [localName, setLocalName] = useState("");
  const partName = localName || sp.get("part") || "";
  const sessionId = sp.get("session") ? Number(sp.get("session")) : undefined;
  const variantParam = sp.get("variant");
  const [variantId, setVariantId] = useState<number | undefined>(variantParam ? Number(variantParam) : undefined);
  // Position lue automatiquement (autorisation demandée une fois) : les magasins les plus près d'abord
  const { pos: me, state: geo, locate } = useMyPosition();
  const wilaya = useMyWilaya();   // sans position : les magasins de la wilaya de l'utilisateur
  const [shops, setShops] = useState<Rec[] | null>(null);
  const [view, setView] = useState<"list" | "map">("list");
  const [error, setError] = useState("");
  const [requestMsg, setRequestMsg] = useState("");
  const [requestSent, setRequestSent] = useState(false);
  const [sort, setSort] = useState<"near" | "price">("near");
  // Neuf (origine et adaptable) ou occasion (casses comprises) : offres de cet état seulement
  const [cond, setCond] = useState<"all" | "neuf" | "occasion">("all");
  const [offline, setOffline] = useState<string | null>(null);
  // Photo de la pièce usée ou de son étiquette, jointe à la demande (réduite sur le téléphone)
  const [photo, setPhoto] = useState<{ blob: Blob; url: string } | null>(null);
  const [photoErr, setPhotoErr] = useState("");
  async function pickPhoto(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (!f) return;
    setPhotoErr("");
    try {
      const blob = await shrinkPhoto(f);
      if (photo) URL.revokeObjectURL(photo.url);
      setPhoto({ blob, url: URL.createObjectURL(blob) });
    } catch {
      setPhotoErr(t("requests.photo.error"));
    }
  }

  useEffect(() => {
    if (!variantParam) setVariantId(vehicleStore.get()?.variantId);
  }, [variantParam]);

  useEffect(() => {
    if (!categoryId || (getLang() === "fr" && sp.get("part"))) return;
    api<{ id: number; name: string; children: { id: number; name: string }[] }[]>("/parts/categories")
      .then((fams) => setLocalName(fams.flatMap((f) => [f, ...f.children]).find((c) => c.id === categoryId)?.name ?? ""))
      .catch(() => undefined);
  }, [categoryId, sp]);

  useEffect(() => {
    if (!categoryId) return;
    const q = new URLSearchParams({ category_id: String(categoryId) });
    if (variantId) q.set("variant_id", String(variantId));
    if (me) {
      q.set("lat", String(me[0]));
      q.set("lng", String(me[1]));
    } else if (wilaya) q.set("wilaya", wilaya);
    if (cond !== "all") q.set("condition", cond);
    q.set("sort", sort);
    // Réponse périmée ignorée : la liste demandée sans la position peut arriver après celle classée par distance
    let current = true;
    api<Rec[]>(`/shops/recommend?${q}`)
      .then((list) => {
        if (!current) return;
        setShops(list);
        setOffline(null);
        // Magasins du dernier diagnostic : gardés sur l'appareil, pour appeler même sans réseau
        if (sessionId && cond === "all") lastDiagnosis.saveShops(sessionId, categoryId, partName, list);
      })
      .catch((e) => {
        if (!current) return;
        const saved = lastDiagnosis.get()?.shops;
        if (e instanceof ApiError && e.status === 0 && saved && saved.categoryId === categoryId) {
          setShops(saved.list as Rec[]);
          setOffline(saved.savedAt);
          return;
        }
        setError(e instanceof ApiError && e.status === 0 ? t("offline.none") : t("common.error"));
      });
    return () => { current = false; };
  }, [categoryId, variantId, me, wilaya, sessionId, partName, cond, sort]);

  async function broadcast() {
    try {
      const r = await api<{ id: number; token: string; notified_shops: number }>("/part-requests", {
        method: "POST", json: { category_id: categoryId, variant_id: variantId ?? null, session_id: sessionId ?? null,
          mechanic_job_id: jobStore.get()?.id ?? null },   // mécanicien : demande rangée sur la fiche de la voiture
      });
      requestStore.add({ id: r.id, token: r.token });   // suivi des réponses, même sans compte
      if (photo) {
        await api(`/part-requests/${r.id}/photo?token=${encodeURIComponent(r.token)}`, { method: "POST", body: photoForm(photo.blob) })
          .catch(() => setPhotoErr(t("requests.photo.notSent")));
      }
      setRequestSent(r.notified_shops > 0);
      setRequestMsg(r.notified_shops ? t("shops.request.sent", { n: r.notified_shops }) : t("shops.request.none"));
    } catch {
      setRequestMsg(t("common.error"));
    }
  }

  const ctx = useMemo(() => ({ categoryId, variantId, sessionId, partName }), [categoryId, variantId, sessionId, partName]);
  if (!categoryId) return <AllShops />;

  return (
    <section>
      <h1>{t("shops.title")} {partName.toLowerCase()}</h1>
      {vehicleStore.get() && variantId && <p className="meta">{t("result.for")} {vehicleStore.get()?.label}</p>}

      <div className="actions" style={{ alignItems: "center" }}>
        <div className="toggle" role="group">
          <button aria-pressed={view === "list"} onClick={() => setView("list")}>{t("shops.list")}</button>
          <button aria-pressed={view === "map"} onClick={() => setView("map")}>{t("shops.map")}</button>
        </div>
      </div>
      <LocationAsk state={geo} onAllow={locate} what={t("geo.what.shops")} />
      {!me && <WilayaLine />}

      {offline && (
        <p className="notice offline-note" role="status">
          {t("offline.shops", { date: new Date(offline).toLocaleString(locale(), { dateStyle: "short", timeStyle: "short" }) })}
        </p>
      )}
      {error && <p className="err" role="alert">{error}</p>}
      {!shops && !error && <Loading />}
      {/* Filtres sur une seule ligne : neuf ou occasion, puis le tri (les plus près ou le prix) */}
      {shops && (shops.length > 0 || cond !== "all") && view === "list" && (
        <div className="filters">
          <select className="cond-select" aria-label={t("shops.cond")} value={cond}
            onChange={(e) => setCond(e.target.value as "all" | "neuf" | "occasion")}>
            {(["all", "neuf", "occasion"] as const).map((c) => <option key={c} value={c}>{t(`shops.cond.${c}`)}</option>)}
          </select>
          {shops.length > 0 && (
            <div className="toggle sort-toggle" role="group" aria-label={t("shops.sort")}>
              <button aria-pressed={sort === "near"} onClick={() => setSort("near")}>{t("shops.sort.near")}</button>
              <button aria-pressed={sort === "price"} onClick={() => setSort("price")}>{t("shops.sort.price")}</button>
            </div>
          )}
        </div>
      )}
      {shops && shops.length === 0 && <p>{t(cond === "all" ? "shops.empty" : `shops.cond.empty.${cond}`)}</p>}

      {shops && shops.length > 0 && view === "map" && <ShopMap shops={shops} me={me} />}
      {shops && shops.length > 0 && view === "list" && (
        <ol className="shops">
          {shops.map((s) => (
            <li className="shop" key={s.id}>
              <h3>
                <Link href={`/magasins/${s.id}`}><bdi>{s.name}</bdi></Link>
                {s.is_demo && <span className="tag-demo" title={t("shops.demo")}>{t("shops.demo.tag")}</span>}
              </h3>
              <div className="shop-badges">
                {s.verified && <span className="badge-verified">{t("shop.verified")}</span>}
                {s.fast_reply && <span className="badge-verified badge-fast">{t("stats.fast")}</span>}
                {s.open_status && <span className={`open-pill ${s.open_status.open ? "is-open" : ""}`}>{s.open_status.label}</span>}
                {s.rating && <StarsShow avg={s.rating.avg} count={s.rating.count} small />}
                {s.in_stock === false && !s.offer && <span className="meta">{t("shops.stock.declared")}</span>}
              </div>
              {s.distance_km != null && <span className="shop-distance">{t("geo.distance", { km: fmtKm(Math.round(s.distance_km * 10) / 10) })}</span>}
              <span className="meta">{[s.commune, s.landmark, s.open_status ? null : s.hours].filter(Boolean).map(iso).join(" · ")}</span>
              {s.offer && (
                <div className="offer">
                  <strong className="offer-price">{fmtDA(s.offer.price)}</strong>
                  <span className="meta">
                    {s.offer.title} · {t(`shop.condition.${s.offer.condition}`)}
                    {s.offer.compatible === true && <> · <span className="ok">{t("shops.offer.fits")}</span></>}
                    {s.offer.compatible === false && ` · ${t("shops.offer.check")}`}
                    {s.offer.count > 1 && ` · ${t("shops.offer.more", { n: s.offer.count - 1 })}`}
                  </span>
                  {s.offer.confirmed_days != null && s.offer.confirmed_days > 30 && (
                    <span className="meta">{t("shops.offer.age", { n: s.offer.confirmed_days })}</span>
                  )}
                </div>
              )}
              <ul className="reasons">
                {s.reasons.map((r) => <li key={r} className={r === t("shops.stale") ? "warn" : undefined}>{r}</li>)}
              </ul>
              <ShopContact shop={s} ctx={ctx} />
            </li>
          ))}
        </ol>
      )}

      {!offline && <PriceHistory categoryId={categoryId} />}
      {!offline && <PriceFollow categoryId={categoryId} variantId={variantId} />}
      {!offline && (
        <p className="help garage-link">
          {t("garages.needOne")}{" "}
          <Link href={`/garages?${new URLSearchParams({ category: String(categoryId), part: partName })}`}>{t("garages.find")}</Link>
        </p>
      )}

      <div className="section card request-box">
        <p className="help" style={{ marginTop: 0 }}>{t("requests.photo.help")}</p>
        <div className="photo-row">
          {photo && <img src={photo.url} alt={t("requests.photo.alt")} className="thumb thumb-large" />}
          <label className="btn btn-ghost photo-button">
            {photo ? t("shop.photo.change") : t("requests.photo.add")}
            <input type="file" accept="image/*" capture="environment" onChange={pickPhoto} hidden />
          </label>
          {photo && <button type="button" className="chip" onClick={() => { URL.revokeObjectURL(photo.url); setPhoto(null); }}>{t("carnet.remove")}</button>}
        </div>
        {photoErr && <p className="err" role="alert">{photoErr}</p>}
        <button className="btn btn-ghost" onClick={broadcast} disabled={requestSent}>{t("shops.request")}</button>
        {requestMsg && <p className="help" role="status">{requestMsg}</p>}
        {requestSent && <Link className="btn" href="/demandes">{t("requests.follow")}</Link>}
      </div>
    </section>
  );
}

export default function ShopsPage() {
  return (
    <Suspense fallback={<Loading />}>
      <Shops />
    </Suspense>
  );
}
