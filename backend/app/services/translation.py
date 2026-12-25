"""Contenu du serveur en arabe (03/12/2026).

Le serveur garde et calcule tout en français (base, diagnostic, règles). Quand l'interface est en arabe, elle l'annonce
par l'en-tête `X-Lang: ar` ; le middleware de `main.py` passe alors chaque réponse JSON par `localize`, qui remplace :
- les textes exacts des référentiels (pannes, questions, pièces, messages, entretien, spécialités, codes OBD), traduits
  dans `data/seed/traductions_ar.json` ;
- les phrases fabriquées par le serveur (raisons du classement, horaires, ouvert ou fermé, messages d'erreur avec une
  valeur), par des motifs ;
- un message fait de plusieurs phrases connues (conseils de sûreté de plusieurs voyants), phrase par phrase.
Tout le reste (noms des magasins, textes des utilisateurs, rappels officiels en français) passe tel quel.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from ..config import get_settings

DAYS = {"Lun": "الإثنين", "Mar": "الثلاثاء", "Mer": "الأربعاء", "Jeu": "الخميس", "Ven": "الجمعة", "Sam": "السبت", "Dim": "الأحد"}
DAY = "(?:Lun|Mar|Mer|Jeu|Ven|Sam|Dim)"
HOUR = r"\d{1,2}h(?:\d\d)?"


def wants_arabic(header: str | None) -> bool:
    return (header or "").strip().lower().startswith("ar")


@lru_cache
def table() -> dict[str, str]:
    path = Path(get_settings().data_dir) / "seed" / "traductions_ar.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for section in data["sections"].values():
        out.update(section)
    # Nom français entre parenthèses à la fin (« … (Plaquettes avant) ») : isolé de gauche à droite (FSI … PDI), pour
    # que les parenthèses ne se croisent pas quand la ligne arabe se coupe au milieu.
    return {fr: re.sub(r"\s\(([^()]*[A-Za-z][^()]*)\)$", " \u2068(\\1)\u2069", ar) for fr, ar in out.items()}


@lru_cache
def _lower() -> dict[str, str]:
    """Noms en minuscules (« vend disques de frein ») -> arabe sans le rappel français entre parenthèses."""
    return {fr.lower(): re.sub("\\s*\u2068?\\([^)]*\\)\u2069?$", "", ar) for fr, ar in table().items()}


@lru_cache
def _long_phrases() -> list[tuple[str, str]]:
    """Phrases assez longues pour être cherchées à l'intérieur d'un message composé, les plus longues d'abord."""
    return sorted(((fr, ar) for fr, ar in table().items() if len(fr) >= 40), key=lambda x: -len(x[0]))


@lru_cache
def _places() -> dict[str, str]:
    """Communes et wilayas : nom français -> nom arabe (data/seed/geo_algerie.json)."""
    geo = json.loads((Path(get_settings().data_dir) / "seed" / "geo_algerie.json").read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for x in geo["communes"] + geo["wilayas"]:
        if x.get("nom_ar"):
            out.setdefault(x["nom_fr"], x["nom_ar"])
    return out


def _clock(h: str) -> str:
    """« 8h30 » -> « 8:30 » : lisible en arabe."""
    hour, _, minute = h.partition("h")
    return f"{int(hour)}:{minute or '00'}"


def _range(a: str, b: str) -> str:
    """Plage d'heures isolée de gauche à droite (LRI … PDI) : « 8:00 – 18:00 » ne se retourne pas dans une ligne arabe."""
    return f"\u2066{_clock(a)} – {_clock(b)}\u2069"


def _days(label: str) -> str:
    return re.sub(DAY, lambda m: DAYS[m.group(0)], label).replace(", ", "، ")


def _vend(m: re.Match) -> str | None:
    """« vend disques de frein », « vend Renault » : une famille connue ou un nom de marque court, rien d'autre
    (un texte d'utilisateur qui commencerait par « vend » ne doit pas être touché)."""
    what = m.group(1)
    if what.lower() in _lower():
        return "يبيع " + _lower()[what.lower()]
    return "يبيع " + what if len(what) <= 25 and len(what.split()) <= 2 else None


PATTERNS: list[tuple[re.Pattern, Any]] = [
    (re.compile(r"^a la pièce au catalogue \(réf\. (.+)\)$"), lambda m: f"القطعة موجودة في الكتالوج (المرجع {m.group(1)})"),
    (re.compile(r"^vend (.+)$"), _vend),
    (re.compile(r"^à (\d+(?:,\d+)?) km$"), lambda m: f"على بعد {m.group(1)} كم"),
    (re.compile(r"^pièce trouvée par (\d+) clients?$"),
     lambda m: "وجد زبون واحد القطعة هنا" if m.group(1) == "1" else f"وجد {m.group(1)} زبائن القطعة هنا"),
    (re.compile(r"^noté (\d+,\d)/5 par (\d+) clients?$"), lambda m: f"تقييم {m.group(1)}/5 من {m.group(2)} زبائن"),
    (re.compile(rf"^({DAY}(?:(?:-|, ){DAY})*) ({HOUR})-({HOUR})(?: \(pause ({HOUR})-({HOUR})\))?$"),
     lambda m: f"{_days(m.group(1))} {_range(m.group(2), m.group(3))}"
     + (f" (استراحة {_range(m.group(4), m.group(5))})" if m.group(4) else "")),
    (re.compile(rf"^Ouvert, ferme à ({HOUR})$"), lambda m: f"مفتوح، يغلق على {_clock(m.group(1))}"),
    (re.compile(rf"^En pause, rouvre à ({HOUR})$"), lambda m: f"في استراحة، يعيد الفتح على {_clock(m.group(1))}"),
    (re.compile(r"^Fermé exceptionnellement jusqu'au (\d\d/\d\d)(.*)$"), lambda m: f"مغلق استثنائيًا إلى غاية {m.group(1)}{m.group(2)}"),    # Messages d'erreur de l'API qui contiennent une valeur
    (re.compile(r"^Value error, (.+)$", re.S), lambda m: translate(m.group(1))),
    (re.compile(r"^Code OBD-II invalide : (\S+)\. Un code commence"),
     lambda m: f"رمز OBD-II غير صالح: {m.group(1)}. يبدأ الرمز بـ P أو C أو B أو U، ثم 4 خانات أولها من 0 إلى 3 "
               "(مثال: P0420). تحقق من قراءة الجهاز."),
    (re.compile(r"^Prénom ou nom : (.+)$"), lambda m: f"الاسم أو اللقب: {translate(m.group(1))}"),
    (re.compile(r"^Accès inconnu : (.+)$"), lambda m: f"صلاحية غير معروفة: {m.group(1)}"),
    (re.compile(r"^Champ impossible à effacer : (.+)$"), lambda m: f"حقل لا يمكن مسحه: {m.group(1)}"),
    (re.compile(r"^[Ss]pécialité inconnue : (.+)$"), lambda m: f"تخصص غير معروف: {m.group(1)}"),
    (re.compile(r"^(?:Véhicule inconnu|véhicule non reconnu) : (.+)$"), lambda m: f"سيارة غير معروفة: {m.group(1)}"),
    (re.compile(r"^commune inconnue : (.+)$"), lambda m: f"بلدية غير معروفة: {m.group(1)}"),
    (re.compile(r"^famille (?:de pièces inconnue|introuvable) : (.+)$"), lambda m: f"عائلة قطع غير معروفة: {m.group(1)}"),
    (re.compile(r"^marque inconnue : (.+)$"), lambda m: f"علامة غير معروفة: {m.group(1)}"),
    (re.compile(r"^(\d+) voitures au plus par compte$"), lambda m: f"{m.group(1)} سيارات على الأكثر لكل حساب"),
    (re.compile(r"^(\d+) pièces suivies au plus : retirez-en une$"), lambda m: f"{m.group(1)} قطع متابَعة على الأكثر: أزل واحدة"),
    (re.compile(r"^Le compteur affichait déjà (\d+) km le (\S+) : vérifiez le kilométrage$"),
     lambda m: f"كان العداد يشير إلى {m.group(1)} كم في {m.group(2)}: تحقق من عدد الكيلومترات"),
    (re.compile(r"^Le compteur affichait (\d+) km le (\S+), plus tard : vérifiez le kilométrage$"),
     lambda m: f"كان العداد يشير إلى {m.group(1)} كم في {m.group(2)}، في تاريخ لاحق: تحقق من عدد الكيلومترات"),
]


def translate(text: str) -> str:
    t = table()
    if text in t:
        return t[text]
    for pattern, repl in PATTERNS:
        m = pattern.match(text)
        if m and (out := repl(m)) is not None:
            return out
    if len(text) >= 80:   # message fait de plusieurs phrases connues (conseils de sûreté de plusieurs voyants)
        out = text
        for fr, ar in _long_phrases():
            if fr in out:
                out = out.replace(fr, ar)
        return out
    return text


def localize(value: Any) -> Any:
    """Parcourt une réponse JSON et traduit chaque texte connu ; les clés et les nombres ne changent pas."""
    if isinstance(value, str):
        return translate(value)
    if isinstance(value, list):
        return [localize(v) for v in value]
    if isinstance(value, dict):
        return {k: _places().get(v, v) if k in ("commune", "wilaya") and isinstance(v, str) else localize(v)
                for k, v in value.items()}
    return value
