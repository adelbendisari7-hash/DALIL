"use client";
// Au-dessus des listes, sans position GPS : la wilaya montrée (celle du compte, ou choisie ici) et « Changer ».
// Sans wilaya connue, la liste demande d'abord d'en choisir une.
import { useEffect, useState } from "react";
import { t } from "@/lib/i18n";
import { chooseWilaya, loadWilayas, placeName, useMyWilaya, type Wilaya } from "@/lib/territoire";

export default function WilayaLine() {
  const code = useMyWilaya();
  const [wilayas, setWilayas] = useState<Wilaya[]>([]);
  const [open, setOpen] = useState(false);
  useEffect(() => { loadWilayas().then(setWilayas).catch(() => undefined); }, []);
  const current = wilayas.find((w) => w.code === code);

  if (!code || open) {
    return (
      <div className="wilaya-line">
        <label htmlFor="wilaya-line">{code ? t("geo.wilaya") : t("geo.wilaya.pick")}</label>
        <select id="wilaya-line" value={code ?? ""} autoFocus={open}
          onChange={(e) => { chooseWilaya(e.target.value || null); setOpen(false); }}>
          <option value="">{t("geo.wilaya.choose")}</option>
          {wilayas.map((w) => <option key={w.code} value={w.code}>{w.code} · {placeName(w.nom_fr, w.nom_ar)}</option>)}
        </select>
      </div>
    );
  }
  return (
    <p className="geo-line">
      {t("geo.wilaya.shown", { name: current ? placeName(current.nom_fr, current.nom_ar) : code })}{" "}
      <button type="button" className="link-btn" onClick={() => setOpen(true)}>{t("geo.change")}</button>
    </p>
  );
}
