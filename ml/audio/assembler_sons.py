"""Rassemble les jeux de sons téléchargés (ml/audio/telecharger_sons.py) en un seul jeu d'entraînement, rejouable.

    python ml/audio/assembler_sons.py            # -> data/processed/sons/clips/*.wav + manifeste.csv + bilan.json

Règles :
- tout est converti par ffmpeg en extraits de 5 s, mono, 16 kHz (le format de l'application) ; au plus 6 extraits par
  fichier d'origine pour qu'un long enregistrement ne pèse pas plus que les autres ; un fichier de 1 à 5 s est bouclé
  (Car Diagnostics : extraits de 1,5 s) ;
- étiquettes communes : `etat` (normal, anormal, moteur_inconnu, fond), `type` de panne, `contexte`
  (ralenti, demarrage, freinage, roulage, moteur, fond, banc_miniature) ;
- découpage par **fichier d'origine** (`groupe`) : aucun morceau d'un même enregistrement dans deux parties ;
- `test` ne contient que de **vrais** enregistrements de pannes et de moteurs sains (jamais le cliquetis synthétique de
  Revix, qui part entièrement à l'entraînement) ; `val` sert aux réglages, `test` n'est regardé qu'à la fin ;
- DCASE (voiture miniature) reste à part (`contexte = banc_miniature`) : pour mettre au point la méthode seulement.

`usage` vaut `interne` pour les jeux à licence floue ou non commerciale (voir data/SOURCES.md) : ils servent à
l'entraînement et aux mesures, jamais republiés.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import subprocess
import sys
import wave
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "audio"
OUT = ROOT / "data" / "processed" / "sons"
SR, CLIP_S, MAX_CLIPS, MIN_S = 16000, 5.0, 6, 1.0
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".mp4", ".aac", ".webm"}


def item(path, source, etat, type_, contexte, groupe=None, synth=0, usage="interne", split=None):
    return {"path": Path(path), "source": source, "etat": etat, "type": type_, "contexte": contexte,
            "groupe": groupe or f"{source}:{Path(path).stem}", "synthetique": synth, "usage": usage, "split": split}


def revix():
    base = RAW / "revix" / "engine_sounds_hf_dataset" / "audio_files"
    for d in base.glob("*"):
        knock = "knocking" in d.name
        for f in d.glob("*.wav"):   # le cliquetis est ajouté par-dessus de vrais moteurs : entraînement seulement
            yield item(f, "revix", "anormal" if knock else "normal", "cliquetis" if knock else "aucun", "moteur",
                       synth=int(knock), usage="libre", split="train")


def aimechanic():
    base = RAW / "aimechanic" / "ai-mechanic-export"
    m = {"idling": ("normal", "aucun", "ralenti"), "normal engine inside cabin": ("normal", "aucun", "ralenti"),
         "air leak engine inside cabin": ("anormal", "prise_air", "ralenti"), "air leak": ("anormal", "prise_air", "ralenti"),
         "oil cap off engine inside cabin": ("anormal", "bouchon_huile", "ralenti"),
         "background noise": ("fond", "aucun", "fond")}
    for f in json.loads((base / "info.labels").read_text(encoding="utf-8"))["files"]:
        lab = (f["label"].get("label") or "").lower()
        if lab in m:
            yield item(base / f["path"], "aimechanic", *m[lab], usage="libre")


CARDIAG = {
    "normal_brakes": ("normal", "aucun", "freinage"), "worn_out_brakes": ("anormal", "freins", "freinage"),
    "normal_engine_idle": ("normal", "aucun", "ralenti"), "low_oil": ("anormal", "manque_huile", "ralenti"),
    "power_steering": ("anormal", "direction_assistee", "ralenti"), "serpentine_belt": ("anormal", "courroie", "ralenti"),
    "normal_engine_startup": ("normal", "aucun", "demarrage"), "bad_ignition": ("anormal", "allumage", "demarrage"),
    "dead_battery": ("anormal", "batterie", "demarrage"),
}


def cardiag():
    base = RAW / "cardiag" / "car diagnostics dataset"
    for f in base.rglob("*.wav"):
        cls = f.parent.name
        num = int(re.findall(r"(\d+)", f.stem)[-1]) if re.findall(r"(\d+)", f.stem) else 0
        lab = CARDIAG.get(cls, ("anormal", "multiple", "ralenti"))   # dossiers « combined » : plusieurs pannes à la fois
        # extraits numérotés à la suite, souvent coupés dans une même vidéo : groupés par blocs de 20
        yield item(f, "cardiag", *lab, groupe=f"cardiag:{cls}:{num // 20}")


def hf_telephone():
    m = {"healthy": ("normal", "aucun"), "misfire": ("anormal", "rates"), "belt_issue": ("anormal", "courroie"),
         "tappet_issue": ("anormal", "poussoirs")}
    for f in (RAW / "hf_telephone" / "MyDataSet").glob("*.wav"):
        key = re.sub(r"_\d+$", "", f.stem)
        if key in m:
            yield item(f, "hf_telephone", *m[key], "moteur")


VILLES = [("knock", "cliquetis"), ("pre-ignition", "cliquetis"), ("lifter", "poussoirs"), ("rattle", "claquement"),
          ("belt", "courroie"), ("brake", "freins"), ("bearing", "roulement"), ("cv", "cardan"), ("misfire", "rates"),
          ("vacuum", "prise_air"), ("exhaust", "echappement"), ("muffler", "echappement"), ("stearing", "direction_assistee"),
          ("strut", "train_avant"), ("suspension", "train_avant"), ("stabilizer", "train_avant"), ("radiator", "ventilateur"),
          ("fuel pump", "pompe_carburant"), ("rod", "moteur_casse"), ("seized", "moteur_casse"), ("transimision", "boite"),
          ("universal joint", "cardan"), ("flooded", "noye")]


def villes():
    base = next((RAW / "villes_inclusives").glob("*/Datasets"), None)
    if not base:
        return
    for f in base.rglob("*"):
        if f.suffix.lower() not in AUDIO_EXT:
            continue
        cls = f.parent.name.lower()
        if f.parent.parent.name == "DB2":
            yield item(f, "villes", "fond", "aucun", "fond")
            continue
        t = next((v for k, v in VILLES if k in cls), None)
        if t:
            ctx = "roulage" if t in {"roulement", "cardan", "train_avant", "freins", "boite"} else "moteur"
            yield item(f, "villes", "anormal", t, ctx, split="test")    # vrais cas variés : test seulement


FSD_MOTEUR = {"Engine", "Idling", "Engine_starting", "Car", "Motor_vehicle_(road)"}


def fsd50k():
    base = RAW / "fsd50k"
    p = base / "choisis.csv"
    if not p.exists():
        return
    for r in csv.DictReader(open(p, encoding="utf-8")):
        f = base / "clips" / r["split"] / f"{r['fname']}.wav"
        if f.exists():
            labels = set(r["labels"].split(","))
            if labels & FSD_MOTEUR:
                ctx = "demarrage" if "Engine_starting" in labels else "ralenti" if "Idling" in labels else "moteur"
                yield item(f, "fsd50k", "moteur_inconnu", "aucun", ctx, usage="libre")
            else:
                yield item(f, "fsd50k", "fond", "aucun", "fond", usage="libre")


def esc50():
    base = RAW / "esc50" / "ESC-50-master"
    p = base / "meta" / "esc50.csv"
    if not p.exists():
        return
    for r in csv.DictReader(open(p, encoding="utf-8")):
        f = base / "audio" / r["filename"]
        etat = "moteur_inconnu" if r["category"] == "engine" else "fond"
        yield item(f, "esc50", etat, "aucun", "moteur" if etat != "fond" else "fond", groupe=f"esc50:{r['src_file']}")


def urbansound():
    base = RAW / "urbansound8k"
    meta = next(base.rglob("UrbanSound8K.csv"), None) if base.exists() else None
    if not meta:
        return
    files = {f.name: f for f in base.rglob("*.wav")}
    for r in csv.DictReader(open(meta, encoding="utf-8")):
        f = files.get(r["slice_file_name"])
        if f:
            idle = r["class"] == "engine_idling"
            yield item(f, "urbansound8k", "moteur_inconnu" if idle else "fond", "aucun", "ralenti" if idle else "fond",
                       groupe=f"us8k:{r['fsID']}")


def audioset():
    base = RAW / "audioset"
    p = base / "choisis.csv"
    if not p.exists():
        return
    for r in csv.DictReader(open(p, encoding="utf-8")):
        f = base / "clips" / f"{r['ytid']}_{int(float(r['start']))}.wav"
        if not f.exists():
            continue
        labs = set(r["dalil_labels"].split(","))
        if "engine_knocking" in labs:
            yield item(f, "audioset", "anormal", "cliquetis", "moteur", groupe=f"yt:{r['ytid']}")
        elif labs & {"idling", "engine_starting", "accelerating"}:
            ctx = "demarrage" if "engine_starting" in labs else "ralenti" if "idling" in labs else "moteur"
            yield item(f, "audioset", "moteur_inconnu", "aucun", ctx, groupe=f"yt:{r['ytid']}")
        else:
            yield item(f, "audioset", "fond", "aucun", "fond", groupe=f"yt:{r['ytid']}")


def dcase():
    for f in (RAW / "dcase2020_toycar").rglob("*.wav"):
        anomaly = f.name.startswith("anomaly")
        mid = re.findall(r"id_(\d+)", f.name)
        yield item(f, "dcase_toycar", "anormal" if anomaly else "normal", "anomalie_miniature" if anomaly else "aucun",
                   "banc_miniature", groupe=f"toycar:{mid[0] if mid else 0}:{f.parent.name}",
                   split="test" if f.parent.name == "test" else "train")


SOURCES = [revix, aimechanic, cardiag, hf_telephone, villes, fsd50k, esc50, urbansound, audioset, dcase]


def decode(path: Path) -> np.ndarray | None:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, timeout=300)
    if r.returncode != 0 or not r.stdout:
        return None
    return np.frombuffer(r.stdout, dtype=np.float32)


def clips_of(x: np.ndarray) -> list[np.ndarray]:
    n = int(SR * CLIP_S)
    if len(x) < SR * MIN_S:
        return []
    if len(x) < n:                       # 1 à 5 s : bouclé jusqu'à 5 s
        x = np.tile(x, int(np.ceil(n / len(x))))[:n]
    starts = list(range(0, len(x) - n + 1, n))
    if len(starts) > MAX_CLIPS:          # long enregistrement : extraits répartis sur toute la durée
        starts = [starts[int(i)] for i in np.linspace(0, len(starts) - 1, MAX_CLIPS)]
    out = []
    for s in starts:
        c = x[s:s + n]
        if float(np.sqrt(np.mean(c ** 2))) > 1e-3:   # extrait muet : écarté
            out.append(c)
    return out


def write_wav(path: Path, x: np.ndarray) -> None:
    peak = float(np.abs(x).max()) or 1.0
    x = x / peak * 0.9 if peak > 1.0 else x
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def assign_split(it: dict) -> str:
    if it["split"]:
        return it["split"]
    h = int(hashlib.md5(it["groupe"].encode()).hexdigest(), 16) % 100   # stable : même groupe, même partie
    real_fault_source = it["source"] in {"hf_telephone", "cardiag", "audioset", "aimechanic"}
    if real_fault_source and it["etat"] in {"normal", "anormal"}:
        return "test" if h < 20 else "val" if h < 35 else "train"
    return "val" if h < 15 else "train"


def main() -> None:
    clips_dir = OUT / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    items = [it for src in SOURCES for it in src()]
    print(f"{len(items)} fichiers d'origine", flush=True)

    def work(it):
        x = decode(it["path"])
        if x is None:
            return []
        rows = []
        split = assign_split(it)
        key = hashlib.md5(str(it["path"]).encode()).hexdigest()[:12]
        for i, c in enumerate(clips_of(x)):
            cid = f"{it['source']}_{key}_{i}"
            dest = clips_dir / f"{cid}.wav"
            if not dest.exists():
                write_wav(dest, c)
            rows.append({"clip_id": cid, "source": it["source"], "origine": str(it["path"].relative_to(RAW)),
                         "groupe": it["groupe"], "etat": it["etat"], "type": it["type"], "contexte": it["contexte"],
                         "synthetique": it["synthetique"], "usage": it["usage"], "split": split})
        return rows

    with ThreadPoolExecutor(8) as ex:
        rows = [r for rs in ex.map(work, items) for r in rs]
    rows.sort(key=lambda r: r["clip_id"])
    cols = ["clip_id", "source", "origine", "groupe", "etat", "type", "contexte", "synthetique", "usage", "split"]
    with open(OUT / "manifeste.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    groups = {}
    for r in rows:
        groups.setdefault(r["groupe"], set()).add(r["split"])
    leaks = [g for g, s in groups.items() if len(s) > 1]
    bilan = {"extraits": len(rows), "fichiers": len(items), "fuites_entre_parties": len(leaks),
             "par_source": Counter(r["source"] for r in rows), "par_etat": Counter(r["etat"] for r in rows),
             "par_split_etat": Counter(f"{r['split']}:{r['etat']}" for r in rows),
             "pannes": Counter(f"{r['type']}" for r in rows if r["etat"] == "anormal"),
             "pannes_test": Counter(r["type"] for r in rows if r["etat"] == "anormal" and r["split"] == "test")}
    (OUT / "bilan.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False, indent=1))
    if leaks:
        sys.exit(f"fuite entre parties : {leaks[:5]}")


if __name__ == "__main__":
    random.seed(0)
    main()
