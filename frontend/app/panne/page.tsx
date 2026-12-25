"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { iso, locale, t } from "@/lib/i18n";
import { directionsUrl, useMyPosition } from "@/lib/position";
import WilayaLine from "@/components/WilayaLine";
import { useMyWilaya } from "@/lib/territoire";
import Loading from "@/components/Logo";
import { StarsShow } from "@/components/Stars";

type Help = {
  id: number; name: string; commune: string | null; phone: string | null; whatsapp: string | null; is_demo: boolean;
  landmark: string | null; hours: string | null; open_status: { open: boolean; label: string } | null;
  specialties: string[]; distance_km: number | null; lat: number | null; lng: number | null; rating?: { avg: number; count: number } | null;
};
type Data = { towing: Help[]; garages: Help[] };

// Numéros d'urgence publics en Algérie (gratuits)
const NUMBERS = [
  { id: "protection", number: "14" },
  { id: "gendarmerie", number: "1055" },
  { id: "police", number: "17" },
];
const STEPS = ["hazard", "park", "vest", "out", "triangle", "wait"];

const mapsLink = (lat: number, lng: number) => `https://maps.google.com/?q=${lat.toFixed(5)},${lng.toFixed(5)}`;
const digits = (p: string) => p.replace(/\D/g, "");

function HelpList({ items, title, empty }: { items: Help[]; title: string; empty: string }) {
  const [demo, setDemo] = useState<number | null>(null);
  function contact(h: Help, channel: "call" | "whatsapp" | "directions", e: React.MouseEvent) {
    api("/contact-events", { method: "POST", json: { shop_id: h.id, channel } }).catch(() => undefined);
    if (h.is_demo) {
      e.preventDefault();
      setDemo(h.id);
    }
  }
  return (
    <>
      <h2>{title}</h2>
      {items.length === 0 ? <p className="help">{empty}</p> : (
        <ol className="shops">
          {items.map((h) => (
            <li className="shop garage" key={h.id}>
              <h3>
                <Link href={`/magasins/${h.id}`}>{h.name}</Link>
                {h.is_demo && <span className="tag-demo">{t("shops.demo.tag")}</span>}
              </h3>
              <div className="shop-badges">
                {h.open_status && <span className={`open-pill ${h.open_status.open ? "is-open" : ""}`}>{h.open_status.label}</span>}
                {h.rating && <StarsShow avg={h.rating.avg} count={h.rating.count} small />}
                {h.distance_km != null && <span className="meta">{t("roadside.distance", { km: h.distance_km.toLocaleString(locale(), { maximumFractionDigits: 1 }) })}</span>}
              </div>
              <span className="meta">{[h.commune, h.landmark, h.open_status ? null : h.hours].filter(Boolean).map(iso).join(" · ")}</span>
              <div className="actions">
                {h.phone && <a className="btn" href={`tel:${h.phone}`} onClick={(e) => contact(h, "call", e)}>{t("roadside.call")}</a>}
                {h.whatsapp && (
                  <a className="btn btn-ghost" href={`https://wa.me/${digits(h.whatsapp)}?text=${encodeURIComponent(t("roadside.whatsappText"))}`}
                    target="_blank" rel="noopener noreferrer" onClick={(e) => contact(h, "whatsapp", e)}>WhatsApp</a>
                )}
                {h.lat != null && h.lng != null && (
                  <a className="btn btn-route" href={h.is_demo ? "#" : directionsUrl(h.lat, h.lng)} target="_blank"
                    rel="noopener noreferrer" onClick={(e) => contact(h, "directions", e)}>{t("shops.directions")}</a>
                )}
              </div>
              {demo === h.id && <p className="notice" role="status">{t("shops.demo.blocked")}</p>}
            </li>
          ))}
        </ol>
      )}
    </>
  );
}

/** En panne sur la route : se mettre en sécurité, numéros d'urgence, position à partager, dépanneurs et garages
 * proches (ouverts d'abord). La position reste sur le téléphone, sauf pour chercher les secours proches. */
export default function Roadside() {
  // Position lue automatiquement si l'autorisation est déjà accordée ; sinon, le bouton la demande
  const { pos: me, state: geo, locate } = useMyPosition();
  const wilaya = useMyWilaya();   // sans position : dépanneurs et garages de la wilaya de l'utilisateur
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");
  const [shared, setShared] = useState("");

  useEffect(() => {
    const q = me ? `?lat=${me[0]}&lng=${me[1]}` : wilaya ? `?wilaya=${wilaya}` : "";
    let current = true;   // réponse périmée (demandée avant la position) ignorée
    api<Data>(`/roadside${q}`).then((d) => { if (current) setData(d); }).catch(() => { if (current) setError(t("common.error")); });
    return () => { current = false; };
  }, [me, wilaya]);

  async function share() {
    if (!me) return;
    const text = t("roadside.shareText", { link: mapsLink(me[0], me[1]) });
    if (navigator.share) {
      try {
        await navigator.share({ text });
        return;
      } catch {
        /* partage annulé : on propose la copie */
      }
    }
    try {
      await navigator.clipboard.writeText(text);
      setShared(t("roadside.copied"));
    } catch {
      setShared(text);
    }
  }

  return (
    <section className="roadside">
      <h1>{t("roadside.title")}</h1>
      <p className="lead">{t("roadside.lead")}</p>

      <div className="card roadside-numbers">
        <h2>{t("roadside.numbers")}</h2>
        <div className="roadside-calls">
          {NUMBERS.map((n) => (
            <a key={n.id} className="btn roadside-call" href={`tel:${n.number}`}>
              <strong>{n.number}</strong>
              <span>{t(`roadside.number.${n.id}`)}</span>
            </a>
          ))}
        </div>
        <p className="help">{t("roadside.numbers.help")}</p>
      </div>

      <h2>{t("roadside.safety")}</h2>
      <ol className="roadside-steps">
        {STEPS.map((s) => <li key={s}>{t(`roadside.step.${s}`)}</li>)}
      </ol>

      <h2>{t("roadside.position")}</h2>
      {me ? (
        <div className="card">
          <p style={{ marginTop: 0 }}>{t("roadside.position.found", { lat: me[0].toFixed(5), lng: me[1].toFixed(5) })}</p>
          <div className="actions">
            <button type="button" className="btn" onClick={share}>{t("roadside.share")}</button>
            <a className="btn btn-ghost" href={`https://wa.me/?text=${encodeURIComponent(t("roadside.shareText", { link: mapsLink(me[0], me[1]) }))}`}
              target="_blank" rel="noopener noreferrer">{t("roadside.shareWhatsapp")}</a>
          </div>
          {shared && <p className="help" role="status">{shared}</p>}
        </div>
      ) : (
        <>
          <div className="actions">
            <button type="button" className={`btn${geo === "busy" ? " is-busy" : ""}`} onClick={locate} disabled={geo === "busy"}>
              {geo === "busy" ? t("shops.locating") : t("roadside.locate")}
            </button>
          </div>
          <p className="help">{t(geo === "denied" || geo === "unavailable" ? "roadside.locate.denied" : geo === "insecure" ? "geo.insecure" : "roadside.locate.help")}</p>
          <WilayaLine />
        </>
      )}

      {error && <p className="err" role="alert">{error}</p>}
      {!data && !error && <Loading />}
      {data && (
        <>
          <HelpList items={data.towing} title={t("roadside.towing")} empty={t("roadside.towing.empty")} />
          <HelpList items={data.garages} title={t("roadside.garages")} empty={t("roadside.garages.empty")} />
        </>
      )}
      <p className="help">{t("roadside.note")}</p>
      <div className="actions"><Link className="btn btn-ghost" href="/">{t("roadside.diagnose")}</Link></div>
    </section>
  );
}
