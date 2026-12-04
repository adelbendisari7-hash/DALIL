"use client";
// Wilaya puis commune (inscription, « Mon compte ») : la liste des communes suit la wilaya choisie. Listes natives
// du téléphone : on y tape les premières lettres pour aller vite (« Tl » -> Tlemcen).
import { useEffect, useState } from "react";
import { t } from "@/lib/i18n";
import { loadCommunes, loadWilayas, placeName, type Commune, type Wilaya } from "@/lib/territoire";

export default function WilayaCommune({ wilaya: initialWilaya, communeId, onChange }: {
  wilaya?: string | null; communeId: number | null; onChange: (communeId: number | null, wilaya: string | null) => void;
}) {
  const [wilayas, setWilayas] = useState<Wilaya[]>([]);
  const [wilaya, setWilaya] = useState<string>(initialWilaya ?? "");
  const [communes, setCommunes] = useState<Commune[]>([]);
  const [error, setError] = useState(false);

  useEffect(() => { loadWilayas().then(setWilayas).catch(() => setError(true)); }, []);
  useEffect(() => {
    if (!wilaya) return setCommunes([]);
    let stop = false;
    loadCommunes(wilaya).then((c) => { if (!stop) setCommunes(c); }).catch(() => setError(true));
    return () => { stop = true; };
  }, [wilaya]);

  function pickWilaya(code: string) {
    setWilaya(code);
    onChange(null, code || null);      // nouvelle wilaya : la commune est à choisir
  }

  return (
    <>
      <div className="row">
        <div>
          <label htmlFor="wilaya">{t("geo.wilaya")}</label>
          <select id="wilaya" required value={wilaya} onChange={(e) => pickWilaya(e.target.value)}>
            <option value="">{t("geo.wilaya.choose")}</option>
            {wilayas.map((w) => <option key={w.code} value={w.code}>{w.code} · {placeName(w.nom_fr, w.nom_ar)}</option>)}
          </select>
        </div>
        <div>
          <label htmlFor="commune">{t("geo.commune")}</label>
          <select id="commune" required disabled={!wilaya} value={communeId ?? ""}
            onChange={(e) => onChange(e.target.value ? Number(e.target.value) : null, wilaya || null)}>
            <option value="">{t("geo.commune.choose")}</option>
            {communes.map((c) => <option key={c.id} value={c.id}>{placeName(c.nom_fr, c.nom_ar)}</option>)}
          </select>
        </div>
      </div>
      {error && <p className="err" role="alert">{t("common.error")}</p>}
    </>
  );
}
