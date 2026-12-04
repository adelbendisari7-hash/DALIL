"""Les 69 wilayas et les communes d'Algérie depuis OpenStreetMap (API Overpass) -> data/seed/geo_algerie.json.

    python data/scripts/build_geo_algerie.py              # interroge Overpass (trois requêtes, quelques minutes)
    python data/scripts/build_geo_algerie.py --cache DIR  # garde / relit les réponses brutes dans DIR (rejouable)

Découpage de 2026 (loi d'avril 2026, Journal officiel n° 25 : 69 wilayas, 1 541 communes). Chaque commune est
rattachée à la wilaya qui la contient sur la carte ; si OpenStreetMap la place dans deux wilayas (ancienne et
nouvelle frontière pas encore corrigée), la nouvelle wilaya (59 à 69) l'emporte.
Code d'une commune = code ONS (`ref:ONS`), le code officiel d'avant le découpage de 2026 (il garde le numéro de
l'ancienne wilaya : une commune d'Aflou commence par 03). La wilaya de rattachement est donnée à part.
Licence : ODbL (« © les contributeurs d'OpenStreetMap »). Voir data/SOURCES.md.
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "seed" / "geo_algerie.json"
OLD_ORAN = ROOT / "data" / "seed" / "geo_oran.json"

# Serveurs publics de l'API Overpass (mêmes données) ; les premiers sont souvent saturés.
MIRRORS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
AREA = 'area["ISO3166-1"="DZ"][admin_level=2]->.dz;'
QUERIES = {
    "wilayas": f"[out:json][timeout:300];{AREA}rel(area.dz)[boundary=administrative][admin_level=4];out tags bb;",
    "communes": f"[out:json][timeout:300];{AREA}rel(area.dz)[boundary=administrative][admin_level=8];out tags center;",
    # Pour chaque wilaya : son identifiant, puis ceux des communes qu'elle contient
    "membership": (f"[out:json][timeout:900];{AREA}rel(area.dz)[boundary=administrative][admin_level=4]->.ws;"
                   "foreach.ws->.w(.w out ids;.w map_to_area->.a;"
                   "rel(area.a)[boundary=administrative][admin_level=8];out ids;);"),
}


def fetch(name: str, cache: Path | None) -> list[dict]:
    if cache and (cache / f"{name}.json").exists():
        return json.loads((cache / f"{name}.json").read_text(encoding="utf-8"))["elements"]
    last = ""
    for url in MIRRORS:
        try:
            r = httpx.post(url, data={"data": QUERIES[name]}, timeout=1200,
                           headers={"User-Agent": "dalil-prototype/0.1"})
            if r.status_code == 200 and r.content[:1] == b"{":
                if cache:
                    cache.mkdir(parents=True, exist_ok=True)
                    (cache / f"{name}.json").write_bytes(r.content)
                return r.json()["elements"]
            last = f"{url} : réponse {r.status_code}"
        except httpx.HTTPError as e:
            last = f"{url} : {e.__class__.__name__}"
        print(f"{last}, essai du serveur suivant")
    raise SystemExit(f"Aucun serveur Overpass n'a répondu ({last}) ; réessayer plus tard.")


# Commune dont la fiche OpenStreetMap n'a pas de code (chef-lieu de la wilaya 44) : code ONS connu
MISSING_CODES = {"Aïn Defla": "4401"}
# Anciens noms de la liste d'Oran (avant le 05/12/2026) écrits autrement dans OpenStreetMap
OLD_SPELLINGS = {"Sidi Chami": "Sidi Chahmi", "Marsat El Hadjadj": "Mersat El Hadjadj", "Ain El Biya": "Aïn El Bia"}


def clean_commune(name: str | None) -> str | None:
    return re.sub(r"^(Commune (de |d'|d’)?|بلدية )", "", name).strip() if name else name


def clean_wilaya(name: str) -> str:
    return re.sub(r"^Wilaya (de |d'|d’)", "", name).strip()


def norm(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def build(cache: Path | None) -> dict:
    wil_el = fetch("wilayas", cache)
    com_el = fetch("communes", cache)
    mem_el = fetch("membership", cache)

    wilayas = {}
    for e in wil_el:
        t = e["tags"]
        code = (t.get("ref") or t.get("ISO3166-2", "").replace("DZ-", "")).zfill(2)
        b = e["bounds"]
        wilayas[e["id"]] = {
            "code": code, "nom_fr": clean_wilaya(t.get("name:fr") or t["name"]),
            "nom_ar": re.sub(r"^ولاية ", "", t.get("name:ar") or "") or None,
            "lat": round((b["minlat"] + b["maxlat"]) / 2, 5), "lng": round((b["minlon"] + b["maxlon"]) / 2, 5),
            # Cadre de la carte : sud, ouest, nord, est
            "bbox": [round(b["minlat"], 4), round(b["minlon"], 4), round(b["maxlat"], 4), round(b["maxlon"], 4)],
        }
    communes_osm = {e["id"]: e for e in com_el}

    # Appartenance : la réponse alterne « wilaya » puis ses communes
    inside: dict[int, set[int]] = {}
    current = None
    for e in mem_el:
        if e["id"] in wilayas and e["id"] not in communes_osm:
            current = e["id"]
        elif e["id"] in communes_osm and current is not None:
            inside.setdefault(e["id"], set()).add(current)

    communes = []
    for cid, e in communes_osm.items():
        t = e["tags"]
        nom_fr = clean_commune(t.get("name:fr") or t.get("name"))
        code = t.get("ref:ONS") or t.get("ref") or MISSING_CODES.get(nom_fr)
        if not code or cid not in inside or "center" not in e:
            print(f"Commune ignorée (code, wilaya ou position manquants) : {t.get('name:fr') or t.get('name')}")
            continue
        wcodes = sorted(wilayas[w]["code"] for w in inside[cid])
        wcode = max(wcodes, key=lambda c: (int(c) >= 59, c))   # nouvelle wilaya d'abord
        communes.append({
            "code": code, "wilaya_code": wcode, "nom_fr": nom_fr, "nom_ar": clean_commune(t.get("name:ar")), "lat": round(e["center"]["lat"], 5), "lng": round(e["center"]["lon"], 5),
        })
    communes.sort(key=lambda c: (c["wilaya_code"], c["code"]))

    # Anciens codes internes d'Oran (3101... séquentiels, avant le 05/12/2026) -> code ONS, par le nom
    aliases = {}
    if OLD_ORAN.exists():
        by_name = {norm(c["nom_fr"]): c["code"] for c in communes if c["wilaya_code"] == "31"}
        for c in json.loads(OLD_ORAN.read_text(encoding="utf-8"))["communes"]:
            key = norm(OLD_SPELLINGS.get(c["nom_fr"], c["nom_fr"]))
            if key in by_name:
                aliases[c["code"]] = by_name[key]
            else:
                print(f"Ancienne commune d'Oran sans correspondance : {c['nom_fr']}")

    return {
        "_note": ("69 wilayas (découpage de 2026) et leurs communes, OpenStreetMap (ODbL, © les contributeurs "
                  "d'OpenStreetMap), produit par data/scripts/build_geo_algerie.py. Code commune = code ONS ; "
                  "position = centre de la commune ; bbox = cadre de la wilaya (sud, ouest, nord, est)."),
        "wilayas": sorted(wilayas.values(), key=lambda w: w["code"]),
        "communes": communes,
        "anciens_codes_oran": aliases,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, help="dossier des réponses brutes d'Overpass (relues si présentes)")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    data = build(args.cache)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(data['wilayas'])} wilayas, {len(data['communes'])} communes, "
          f"{len(data['anciens_codes_oran'])} anciens codes d'Oran -> {args.out}")


if __name__ == "__main__":
    main()
