"use client";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import ShopContact from "@/components/ShopContact";
import LocationAsk from "@/components/LocationAsk";
import WilayaLine from "@/components/WilayaLine";
import { useMyWilaya } from "@/lib/territoire";
import { api } from "@/lib/api";
import { iso, t, fmtKm } from "@/lib/i18n";
import { useMyPosition } from "@/lib/position";
import Loading from "@/components/Logo";
import { StarsShow } from "@/components/Stars";


type Garage = {
  id: number; name: string; commune: string | null; phone: string | null; whatsapp: string | null; is_demo: boolean;
  verified: boolean; landmark: string | null; hours: string | null; open_status: { open: boolean; label: string } | null;
  specialties: string[]; reasons: string[]; distance_km: number | null; match: number; lat: number | null; lng: number | null; rating?: { avg: number; count: number } | null;
};

/** Mécaniciens pour la pièce trouvée par le diagnostic : ceux dont la spécialité la couvre, les plus près d'abord. */
function Garages() {
  const sp = useSearchParams();
  const categoryId = sp.get("category");
  const part = sp.get("part") || "";
  const { pos: me, state: geo, locate } = useMyPosition();
  const wilaya = useMyWilaya();   // sans position : les garages de la wilaya de l'utilisateur
  const [list, setList] = useState<Garage[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const q = new URLSearchParams();
    if (categoryId) q.set("category_id", categoryId);
    if (me) { q.set("lat", String(me[0])); q.set("lng", String(me[1])); } else if (wilaya) q.set("wilaya", wilaya);
    let current = true;   // réponse périmée (demandée avant la position) ignorée
    api<Garage[]>(`/garages/recommend?${q}`).then((l) => { if (current) setList(l); })
      .catch(() => { if (current) setError(t("common.error")); });
    return () => { current = false; };
  }, [categoryId, me, wilaya]);

  return (
    <section>
      <h1>{part ? t("garages.titleFor", { part: part.toLowerCase() }) : t("garages.title")}</h1>
      <p className="lead">{t("garages.lead")}</p>
      <LocationAsk state={geo} onAllow={locate} what={t("geo.what.garages")} />
      {!me && <WilayaLine />}
      {error && <p className="err" role="alert">{error}</p>}
      {!list && !error && <Loading />}
      {list && list.length === 0 && (
        <div className="card">
          <p style={{ marginTop: 0 }}>{t("garages.empty")}</p>
          {categoryId && <Link className="btn btn-ghost" href={`/magasins?category=${categoryId}&part=${encodeURIComponent(part)}`}>{t("garages.backToShops")}</Link>}
        </div>
      )}
      {list && list.length > 0 && (
        <ol className="shops">
          {list.map((g) => (
            <li className="shop garage" key={g.id}>
              <h3>
                <Link href={`/magasins/${g.id}`}><bdi>{g.name}</bdi></Link>
                {g.is_demo && <span className="tag-demo">{t("shops.demo.tag")}</span>}
              </h3>
              <div className="shop-badges">
                {g.verified && <span className="badge-verified">{t("shop.verified")}</span>}
                {g.open_status && <span className={`open-pill ${g.open_status.open ? "is-open" : ""}`}>{g.open_status.label}</span>}
                {g.rating && <StarsShow avg={g.rating.avg} count={g.rating.count} small />}
              </div>
              {g.distance_km != null && <span className="shop-distance">{t("geo.distance", { km: fmtKm(Math.round(g.distance_km * 10) / 10) })}</span>}
              <span className="meta">{[g.commune, g.landmark, g.open_status ? null : g.hours].filter(Boolean).map(iso).join(" · ")}</span>
              {g.specialties.length > 0 && (
                <div className="chips">{g.specialties.map((s) => <span key={s} className="chip chip-static">{s}</span>)}</div>
              )}
              <ul className="reasons">{g.reasons.map((r) => <li key={r}>{r}</li>)}</ul>
              <ShopContact shop={{ ...g, shop_type: "garage" }} ctx={{ partName: part }} />
            </li>
          ))}
        </ol>
      )}
      <p className="help">{t("garages.note")}</p>
    </section>
  );
}

export default function GaragesPage() {
  return (
    <Suspense fallback={<Loading />}>
      <Garages />
    </Suspense>
  );
}
