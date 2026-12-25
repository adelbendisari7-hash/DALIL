"""Import CSV des magasins (back-office, F10) et import Excel/CSV du catalogue (F12)."""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

from fastapi import HTTPException
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models import Brand, Commune, PartCategory, Product, ProductFitment, Shop, ShopBrand, ShopCategory
from ..schemas import MAX_PRICE
from ..security import is_landline, normalize_phone, normalize_shop_phone
from .catalog import CatalogIndex
from .geo import CommuneFinder
from .diagnosis.normalize import normalize

SHOP_COLUMNS = ["name", "phone", "whatsapp", "wilaya", "commune", "lat", "lng", "address", "hours", "brands", "categories",
                "parts_origin", "sale_mode", "shop_type", "specialties", "surveyor", "source", "osm_id"]
# En-têtes français acceptés (liste de visite remplie sur le terrain, data/terrain/) -> colonne d'import.
SHOP_ALIASES = {"nom": "name", "telephone": "phone", "id_osm": "osm_id", "type": "shop_type", "adresse": "address",
                "horaires": "hours", "marques": "brands", "familles": "categories", "origine_des_pieces": "parts_origin",
                "mode_de_vente": "sale_mode", "enqueteur": "surveyor", "specialites": "specialties"}
PRODUCT_COLUMNS = ["titre", "famille", "reference", "marque_piece", "etat", "prix", "en_stock", "compatibilite"]


@dataclass
class ImportReport:
    created: int = 0
    updated: int = 0
    errors: list[dict] = field(default_factory=list)
    notes: list[dict] = field(default_factory=list)  # fusions et numéros écartés, à vérifier sur place


def _first_phone(raw: str) -> str:
    """Un champ peut contenir plusieurs numéros (« 041 00 00 00 / 0661 00 00 00 ») : le premier mobile valide."""
    parts = [x for x in re.split(r"[/;,|]| ou ", str(raw)) if x.strip()]
    if len(parts) > 1:
        for x in parts:
            try:
                return normalize_phone(x)
            except HTTPException:
                continue
        return normalize_shop_phone(parts[0])   # aucun mobile : le premier numéro fixe
    return normalize_shop_phone(str(raw))


def _split(v: str | None) -> list[str]:
    if not v:
        return []
    return [x.strip() for x in str(v).replace("|", ";").replace(",", ";").split(";") if x.strip()]


def _float(v) -> float | None:
    if v in (None, ""):
        return None
    return float(str(v).replace(",", ".").replace(" ", ""))


MAX_IMPORT_BYTES = 5 * 1024 * 1024        # fichier envoyé
MAX_UNZIPPED_BYTES = 50 * 1024 * 1024     # contenu décompressé d'un .xlsx (bombe zip : 5 Mo qui en font 5 Go)
MAX_ROWS = 20_000


class ImportRefused(ValueError):
    status = 413   # trop lourd


class ImportUnreadable(ImportRefused):
    status = 422   # fichier vide, d'un autre format, ou sans les colonnes attendues


def _check_xlsx(content: bytes) -> None:
    """Un .xlsx est une archive zip de fichiers XML : taille décompressée bornée avant toute lecture. Les entités XML
    (« milliard de rires », XXE) sont neutralisées par defusedxml, qu'openpyxl utilise dès qu'il est installé."""
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as z:
            infos = z.infolist()
    except zipfile.BadZipFile:
        raise ImportUnreadable("Fichier Excel illisible") from None
    if len(infos) > 500 or sum(i.file_size for i in infos) > MAX_UNZIPPED_BYTES:
        raise ImportRefused("Fichier Excel trop volumineux une fois ouvert")


async def read_upload(file, limit: int = MAX_IMPORT_BYTES) -> bytes:
    """Lit un fichier envoyé sans jamais garder plus que `limit` octets en mémoire."""
    content = await file.read(limit + 1)
    if len(content) > limit:
        raise ImportRefused(f"Fichier trop lourd ({limit // (1024 * 1024)} Mo maximum)")
    return content


def read_table(content: bytes, filename: str) -> list[dict]:
    """Lit un fichier .xlsx ou .csv (séparateur , ; ou tabulation) en liste de dictionnaires aux clés normalisées. Le
    format se lit dans le contenu : un nom de fichier trompeur ne change rien."""
    rows = _read_rows(content, filename)
    if not rows:
        raise ImportUnreadable("Le fichier est vide : aucune ligne sous les titres des colonnes")
    return rows


def _decode(content: bytes) -> str:
    """Excel en français enregistre un CSV en « ANSI » (Windows-1252), ou en UTF-16 pour « texte Unicode »."""
    if content.startswith((b"\xff\xfe", b"\xfe\xff")):
        return content.decode("utf-16", errors="replace")
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return content.decode("cp1252", errors="replace")


def _read_rows(content: bytes, filename: str) -> list[dict]:
    rows: list[dict] = []
    if len(content) > MAX_IMPORT_BYTES:
        raise ImportRefused("Fichier trop lourd (5 Mo maximum)")
    if content.startswith(b"\xd0\xcf\x11\xe0"):
        raise ImportUnreadable("Ancien format Excel (.xls) : ouvrez le fichier et enregistrez-le en .xlsx")
    if content.startswith(b"PK\x03\x04") or filename.lower().endswith((".xlsx", ".xlsm")):
        _check_xlsx(content)
        try:
            wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True, keep_vba=False)
        except Exception:   # archive zip qui n'est pas un classeur (.docx, .ods, fichier abîmé)
            raise ImportUnreadable("Fichier Excel illisible") from None
        ws = wb.active
        it = ws.iter_rows(values_only=True)
        header = [normalize(str(h or "")).replace(" ", "_") for h in next(it, [])]
        for r in it:
            if any(c not in (None, "") for c in r):
                rows.append({header[i]: r[i] for i in range(min(len(header), len(r)))})
                if len(rows) > MAX_ROWS:
                    raise ImportRefused(f"Trop de lignes ({MAX_ROWS} au plus)")
        return rows
    text = _decode(content).lstrip("\r\n")
    if "\0" in text:
        raise ImportUnreadable("Ce fichier n'est ni un tableau Excel ni un fichier CSV")
    header = text.split("\n", 1)[0]
    delimiter = max(";,\t", key=header.count)   # une seule colonne : aucun séparateur, le premier convient
    try:
        for r in csv.DictReader(io.StringIO(text), delimiter=delimiter):
            r.pop(None, None)   # cellules de trop, au-delà des titres
            if any(v and v.strip() for v in r.values()):
                rows.append({normalize(k or "").replace(" ", "_"): v for k, v in r.items()})
            if len(rows) > MAX_ROWS:
                break
    except csv.Error:
        raise ImportUnreadable("Ce fichier n'est ni un tableau Excel ni un fichier CSV") from None
    if len(rows) > MAX_ROWS:
        raise ImportRefused(f"Trop de lignes ({MAX_ROWS} au plus)")
    return rows


FORMULA_START = ("=", "+", "-", "@", chr(9), chr(13))   # = + - @, tabulation, retour chariot

def safe_cell(v):
    """Texte écrit dans un fichier Excel ou CSV : une valeur venue d'un utilisateur ou d'OpenStreetMap qui commence
    par = + - @ deviendrait une formule à l'ouverture (injection de formules) ; elle est préfixée d'une apostrophe."""
    if isinstance(v, str) and v.startswith(FORMULA_START):
        return "'" + v
    return v


def import_shops(db: Session, rows: list[dict], default_source: str = "terrain") -> ImportReport:
    """Crée ou fusionne (même téléphone ou même identifiant OSM) les fiches magasins.

    Chaque ligne est entièrement validée avant toute écriture : une ligne fautive est
    signalée et ignorée, sans laisser de fiche à moitié créée.
    """
    rep = ImportReport()
    now = datetime.now(timezone.utc)
    brands = {normalize(b.name): b.id for b in db.scalars(select(Brand))}
    communes = CommuneFinder(db)
    index = CatalogIndex(db)
    for line, r in enumerate(rows, start=2):
        r = {**{SHOP_ALIASES[k]: v for k, v in r.items() if k in SHOP_ALIASES and v not in (None, "")}, **{
            k: v for k, v in r.items() if v not in (None, "")}}
        try:
            name = str(r.get("name") or r.get("nom") or "").strip()
            if not name:
                raise ValueError("nom manquant")
            phone = _first_phone(r["phone"]) if r.get("phone") else None
            wa = normalize_phone(str(r["whatsapp"])) if r.get("whatsapp") else (None if is_landline(phone) else phone)
            osm_id = str(r.get("osm_id") or "").strip() or None
            commune_id = None
            if r.get("commune"):
                commune_id = communes.find(r["commune"], r.get("wilaya"))
            brand_ids = []
            for b in _split(r.get("brands") or r.get("marques")):
                if normalize(b) not in brands:
                    raise ValueError(f"marque inconnue : {b}")
                brand_ids.append(brands[normalize(b)])
            cat_ids = []
            for c in _split(r.get("categories") or r.get("familles")):
                cat = index.category(c)
                if cat is None:
                    raise ValueError(f"famille de pièces inconnue : {c}")
                cat_ids.append(cat.id)
            lat, lng = _float(r.get("lat")), _float(r.get("lng"))
            from .garages import parse_specialties
            specialties = parse_specialties(str(r.get("specialties") or ""))
        except (ValueError, KeyError, HTTPException) as e:
            rep.errors.append({"line": line, "error": getattr(e, "detail", None) or str(e)})
            continue

        # Même identifiant OSM d'abord, puis même téléphone.
        shop = db.scalar(select(Shop).where(Shop.osm_id == osm_id)) if osm_id else None
        if shop is None and phone:
            shop = db.scalar(select(Shop).where(Shop.phone == phone))
        is_new = shop is None
        # Deux lieux OSM distincts au même téléphone : on fusionne (même commerce probable) sans écraser
        # l'identifiant ni la position du premier, et on le signale pour vérification sur place.
        other_place = not is_new and osm_id and shop.osm_id and shop.osm_id != osm_id
        if other_place:
            rep.notes.append({"line": line, "note": f"même téléphone que la fiche {shop.id} ({shop.name}) : "
                                                   f"{osm_id} fusionné avec {shop.osm_id}, à vérifier sur place"})
        if is_new:
            shop = Shop(name=name, source=str(r.get("source") or default_source), status="draft")
            db.add(shop)
        # Fusion : une valeur existante n'est jamais remplacée par du vide.
        fields = {
            "phone": phone, "whatsapp": wa, "osm_id": osm_id, "commune_id": commune_id,
            "address": r.get("address") or r.get("adresse"), "hours": r.get("hours") or r.get("horaires"),
            "lat": lat, "lng": lng, "sale_mode": r.get("sale_mode"), "shop_type": r.get("shop_type"),
            "surveyor": r.get("surveyor"),
        }
        if other_place:
            for k in ("osm_id", "lat", "lng", "address", "commune_id"):
                fields.pop(k)
        for k, v in fields.items():
            if v not in (None, ""):
                setattr(shop, k, v)
        if r.get("parts_origin"):
            shop.parts_origin = sorted(set(shop.parts_origin or []) | set(_split(r["parts_origin"])))
        if specialties:
            shop.specialties = sorted(set(shop.specialties or []) | set(specialties))
        if shop.source == "terrain":
            shop.visited_at = now
        db.flush()
        src = "declared" if shop.source == "osm" else shop.source
        have_b = {sb.brand_id for sb in shop.brands}
        for bid in brand_ids:
            if bid not in have_b:
                shop.brands.append(ShopBrand(brand_id=bid, source=src, confirmed_at=now))
                have_b.add(bid)
        have_c = {sc.category_id for sc in shop.categories}
        for cid in cat_ids:
            if cid not in have_c:
                shop.categories.append(ShopCategory(category_id=cid, source=src, confirmed_at=now))
                have_c.add(cid)
        db.flush()
        rep.created += is_new
        rep.updated += not is_new
    return rep


PRICE_UNITS = re.compile(r"(?i)\s*(?:da|dzd|dinars?|د\.?\s?ج\.?)\s*$")


def _price(v) -> float | None:
    """Prix d'une ligne du catalogue, écrit comme un magasin l'écrit : « 1 500 DA », « 2.500,00 », « 1.500 ». Un point ou
    une virgule suivis de trois chiffres séparent les milliers. « inf », « nan », un prix négatif ou absurde : refusé."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        price = float(v)
    else:
        t = re.sub(r"[\s'’]", "", PRICE_UNITS.sub("", str(v).strip()))
        m = re.fullmatch(r"(-?\d[\d.,]*?)(?:[.,](\d{1,2}))?", t)
        whole = m.group(1) if m else ""
        if not re.fullmatch(r"-?(?:\d+|\d{1,3}(?:[.,]\d{3})+)", whole):
            raise ValueError(f"prix illisible : {v}")
        price = float(re.sub(r"[.,]", "", whole) + "." + (m.group(2) or "0"))
    if not 0 <= price <= MAX_PRICE:   # faux aussi pour « nan »
        raise ValueError(f"prix impossible : {v}")
    return price


CONDITION_WORDS = {
    "neuf": ("neuf", "neuve", "neufs", "neuves", "nouveau", "new", "جديد", "جديدة"),
    "origine": ("origine", "original", "originale", "d'origine", "oem", "constructeur", "اصلي", "اصلية"),
    "adaptable": ("adaptable", "adaptables", "adapte", "adaptee", "equivalent", "compatible"),
    "occasion": ("occasion", "d'occasion", "occas", "occaz", "casse", "usage", "usagee", "used", "مستعمل", "مستعملة"),
}
CONDITION_OF = {normalize(w): k for k, words in CONDITION_WORDS.items() for w in words}


def _condition(v) -> str:
    """« Neuve », « Occas », « ORIGINE » -> un des quatre états du catalogue ; un autre mot est refusé avec sa ligne."""
    t = normalize(str(v or ""))
    if not t:
        return "neuf"
    if t not in CONDITION_OF:
        raise ValueError(f"état inconnu : {v} (neuf, origine, adaptable ou occasion)")
    return CONDITION_OF[t]


NOT_IN_STOCK = {"non", "0", "false", "faux", "no", "n", "rupture", "en rupture", "epuise", "0.0"}


def _product_key(title: str, ref: str | None, brand: str | None, condition: str, variant_ids) -> tuple:
    """Même produit d'un import à l'autre : même titre et même référence ; sans référence, même titre, même marque, même
    état et mêmes voitures (deux lignes « Filtre à huile » de marques différentes restent deux produits)."""
    if ref:
        return normalize(title), ref.lower()
    return normalize(title), None, normalize(brand or ""), condition, frozenset(variant_ids)


def import_products(db: Session, shop: Shop, rows: list[dict]) -> ImportReport:
    if rows and not {"titre", "title", "nom", "produit", "designation"} & set().union(*(r.keys() for r in rows[:5])):
        raise ImportUnreadable("Colonne « Titre » introuvable : partez du modèle Excel à télécharger")
    rep = ImportReport()
    index, now = CatalogIndex(db), datetime.now(timezone.utc)
    known: dict[tuple, Product] = {}
    for p in db.scalars(select(Product).where(Product.shop_id == shop.id).options(selectinload(Product.fitments))
                        .order_by(Product.id.desc())):
        known[_product_key(p.title, p.oem_ref, p.part_brand, p.condition, [f.variant_id for f in p.fitments])] = p
    new: list[Product] = []
    for line, r in enumerate(rows, start=2):
        try:
            title = str(next((r[k] for k in ("titre", "title", "nom", "produit", "designation") if r.get(k)), "")).strip()
            if not title:
                raise ValueError("titre manquant")
            if len(title) > 200:
                raise ValueError("titre trop long (200 lettres au plus)")
            cat = index.category(str(r.get("famille") or r.get("category") or title))
            if cat is None:
                raise ValueError(f"famille introuvable : {r.get('famille') or title}")
            variant_ids: list[int] = []
            for spec in _split(str(r.get("compatibilite") or "")):
                variants = index.variants(spec)
                if not variants:
                    raise ValueError(f"véhicule non reconnu : {spec}")
                variant_ids += [v.id for v in variants]
            price, condition = _price(r.get("prix")), _condition(r.get("etat"))
        except ValueError as e:
            rep.errors.append({"line": line, "error": str(e)})
            continue
        ref = str(r.get("reference") or r.get("oem_ref") or "").strip()[:60] or None
        brand = str(r.get("marque_piece") or "").strip()[:60] or None
        key = _product_key(title, ref, brand, condition, variant_ids)
        prod = known.get(key)
        rep.created += prod is None
        rep.updated += prod is not None
        if prod is None:
            prod = known[key] = Product(shop_id=shop.id, title=title, fitments=[])
            new.append(prod)
        prod.category_id, prod.oem_ref, prod.price = cat.id, ref, price
        prod.part_brand, prod.condition, prod.price_confirmed_at = brand, condition, now
        prod.in_stock = normalize(str(r.get("en_stock") if r.get("en_stock") is not None else "oui")) not in NOT_IN_STOCK
        have = {f.variant_id for f in prod.fitments}
        for vid in dict.fromkeys(variant_ids):
            if vid not in have:
                prod.fitments.append(ProductFitment(variant_id=vid))
    db.add_all(new)
    db.flush()
    return rep


TEMPLATE_HEADERS = ["Titre", "Famille", "Reference", "Marque_piece", "Etat", "Prix", "En_stock", "Compatibilite"]
TEMPLATE_EXAMPLES = [
    ["Plaquettes de frein avant Logan", "plaquettes avant", "", "Bosch", "adaptable", 4500, "oui", "Dacia Logan 1.5 dCi 2015"],
    ["Filtre à huile", "filtre à huile", "", "Mann", "neuf", 900, "oui", "Renault Symbol 2016; Dacia Logan 1.5 dCi 2015"],
]


def product_template(db: Session) -> bytes:
    """Modèle Excel du catalogue (F12). L'import lit la première feuille seulement : les exemples et la liste des
    familles sont sur des feuilles à part, pour ne jamais être importés par erreur."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Catalogue"
    ws.append(TEMPLATE_HEADERS)
    for c in ws[1]:
        c.font = Font(bold=True)
    ex = wb.create_sheet("Exemples")
    ex.append(TEMPLATE_HEADERS)
    for row in TEMPLATE_EXAMPLES:
        ex.append(row)
    ex.append([])
    ex.append(["Etat : neuf, origine, adaptable ou occasion. En_stock : oui ou non. Prix en dinars."])
    ex.append(["Compatibilite : « Marque Modèle Motorisation Année », plusieurs véhicules séparés par ; (facultatif)."])
    fam = wb.create_sheet("Familles")
    fam.append(["Famille (à recopier dans la colonne Famille)", "Groupe"])
    parents = {c.id: c.name_fr for c in db.scalars(select(PartCategory).where(PartCategory.parent_id.is_(None)))}
    for c in db.scalars(select(PartCategory).where(PartCategory.parent_id.is_not(None)).order_by(PartCategory.parent_id, PartCategory.name_fr)):
        fam.append([c.name_fr, parents.get(c.parent_id, "")])
    for sheet in (ws, ex, fam):
        for col in sheet.columns:
            sheet.column_dimensions[col[0].column_letter].width = max(12, min(45, max(len(str(c.value or "")) for c in col) + 2))
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
