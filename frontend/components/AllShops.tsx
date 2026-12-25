"use client";
// Onglet « Magasins » sans pièce choisie : tous les magasins connus, les plus près d'abord (ou ceux de la wilaya).
// Pour comparer des prix, on cherche d'abord la pièce ; un gérant trouve ici le lien vers son espace.
import dynamic from "next/dynamic";
import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import LoadError from "@/components/LoadError";
import LocationAsk from "@/components/LocationAsk";
import Loading from "@/components/Logo";
import ShopContact from "@/components/ShopContact";
import WilayaLine from "@/components/WilayaLine";
import { api } from "@/lib/api";
import { fmtKm, iso, t } from "@/lib/i18n";
import { distanceKm, useMyPosition } from "@/lib/position";
import { useMyWilaya } from "@/lib/territoire";

const ShopMap = dynamic(() => import("@/components/ShopMap"), { ssr: false });
const PAGE = 30;

type Row = { id: number; name: string; lat: number | null; lng: number | null; commune: string | null; landmark: string | null;
  phone: string | null; whatsapp: string | null; hours: string | null; is_demo: boolean; verified: boolean; shop_type: string;
  open_status: { open: boolean; label: string } | null };

export default function AllShops() {
  const { pos: me, state: geo, locate } = useMyPosition();
  const wilaya = useMyWilaya();
  const [rows, setRows] = useState<Row[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [view, setView] = useState<"list" | "map">("list");
  const [max, setMax] = useState(PAGE);
  const near = Boolean(me);

  const load = useCallback(() => {
    setFailed(false);
    let current = true;   // réponse périmée ignorée (wilaya changée entre-temps)
    api<Row[]>(`/shops${!near && wilaya ? `?wilaya=${wilaya}` : ""}`)
      .then((r) => { if (current) setRows(r.filter((s) => s.shop_type !== "garage")); })
      .catch(() => { if (current) setFailed(true); });
    return () => { current = false; };
  }, [near, wilaya]);
  useEffect(load, [load]);

  const shops = useMemo(() => {
    const list = (rows ?? []).map((s) => ({ ...s, km: me && s.lat != null && s.lng != null ? distanceKm(me, [s.lat, s.lng]) : null }));
    return me ? list.sort((a, b) => (a.km ?? 1e9) - (b.km ?? 1e9)) : list;
  }, [rows, me]);
  const shown = useMemo(() => shops.slice(0, max), [shops, max]);

  return (
    <section>
      <h1>{t("shops.all.title")}</h1>
      <p className="help">{t("shops.all.lead")}</p>
      <div className="actions" style={{ alignItems: "center" }}>
        <Link className="btn btn-primary" href="/pieces">{t("nav.parts")}</Link>
        <div className="toggle" role="group">
          <button aria-pressed={view === "list"} onClick={() => setView("list")}>{t("shops.list")}</button>
          <button aria-pressed={view === "map"} onClick={() => setView("map")}>{t("shops.map")}</button>
        </div>
      </div>
      <LocationAsk state={geo} onAllow={locate} what={t("geo.what.shops")} />
      {!me && <WilayaLine />}
      {failed && <LoadError retry={load} />}
      {!rows && !failed && <Loading />}
      {rows && !failed && shops.length === 0 && <p>{t("shops.all.empty")}</p>}
      {shown.length > 0 && view === "map" && <ShopMap shops={shown} me={me} />}
      {shown.length > 0 && view === "list" && (
        <ol className="shops">
          {shown.map((s) => (
            <li className="shop" key={s.id}>
              <h2 className="shop-name">
                <Link href={`/magasins/${s.id}`}><bdi>{s.name}</bdi></Link>
                {s.is_demo && <span className="tag-demo" title={t("shops.demo")}>{t("shops.demo.tag")}</span>}
              </h2>
              <div className="shop-badges">
                {s.verified && <span className="badge-verified">{t("shop.verified")}</span>}
                {s.open_status && <span className={`open-pill ${s.open_status.open ? "is-open" : ""}`}>{s.open_status.label}</span>}
              </div>
              {s.km != null && <span className="shop-distance">{t("geo.distance", { km: fmtKm(Math.round(s.km * 10) / 10) })}</span>}
              <span className="meta">{[s.commune, s.landmark, s.open_status ? null : s.hours].filter(Boolean).map(iso).join(" · ")}</span>
              <ShopContact shop={s} ctx={{}} />
            </li>
          ))}
        </ol>
      )}
      {shops.length > max && view === "list" && (
        <button type="button" className="btn btn-ghost" onClick={() => setMax(max + PAGE)}>{t("shops.all.more")}</button>
      )}
      <p className="help section">{t("shops.all.owner")} <Link href="/espace-magasin">{t("shops.all.owner.link")}</Link></p>
    </section>
  );
}
