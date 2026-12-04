"""Téléchargement des jeux de sons de moteurs et de bruits (04/12/2026), rejouable : ce qui est déjà là est sauté.

    python ml/audio/telecharger_sons.py                 # toutes les sources
    python ml/audio/telecharger_sons.py revix fsd50k    # seulement celles-ci
    python ml/audio/telecharger_sons.py --liste

Tout va dans data/raw/audio/<source>/ (hors git). Licences et usage : data/SOURCES.md, section « Sons ».
Plusieurs jeux ont une licence floue ou non commerciale : **usage interne seulement** (entraînement et mesures),
jamais republiés. Kaggle passe par ml/kaggle/.venv (clé dans %USERPROFILE%\\.kaggle).
"""
from __future__ import annotations

import argparse
import csv
import io
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "audio"
KAGGLE_PY = ROOT / "ml" / "kaggle" / ".venv" / "Scripts" / "python.exe"

KAGGLE = {
    "revix": "arindaemmanuel/revix-engine-knock-complete-dataset",
    "aimechanic": "eoinedge/ai-mechanic-engine-condition-audio-fault-finding",
    "cardiag": "malakragaie/car-diagnostics-dataset",
    "subf": "sumairaziz/subf-v2-0-dataset-bearing-faults-sound-data",
    "roulements_ottawa": "julienjta/engine-acoustic-emissions",
}
# FSD50K : seulement les catégories utiles (moteurs, véhicules, bruits mécaniques, bruits de fond du téléphone)
FSD50K_LABELS = {"Engine", "Engine_starting", "Idling", "Car", "Motor_vehicle_(road)", "Mechanical_fan", "Rattle",
                 "Hiss", "Tick", "Mechanisms", "Wind", "Traffic_noise_and_roadway_noise", "Speech"}
FSD50K_MAX_PAR_LABEL = 600
# AudioSet : extraits de 10 s sur YouTube (étiquettes CC BY 4.0) ; beaucoup de vidéos ont disparu
AUDIOSET_LABELS = {"/m/01h82_": "engine_knocking", "/m/07pb8fc": "idling", "/t/dd00130": "engine_starting",
                   "/m/07q2z82": "accelerating", "/m/07q6cd_": "squeak", "/m/07qn4z3": "rattle"}
AUDIOSET_MAX_PAR_LABEL = 400
AUDIOSET_CSV = "http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/{}.csv"


def fetch(url: str, dest: Path, tries: int = 20) -> Path:
    """Téléchargement qui reprend là où il s'est arrêté (en-tête Range) : les gros fichiers de Zenodo coupent parfois."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    for _ in range(tries):
        have = tmp.stat().st_size if tmp.exists() else 0
        req = urllib.request.Request(url, headers={"User-Agent": "dalil-audio/1.0", **({"Range": f"bytes={have}-"} if have else {})})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                mode = "ab" if have and r.status == 206 else "wb"
                with open(tmp, mode) as f:
                    shutil.copyfileobj(r, f, length=1 << 20)
            tmp.replace(dest)
            return dest
        except Exception as e:   # coupure : on reprend
            print(f"  reprise après coupure ({e})", flush=True)
    raise RuntimeError(f"échec du téléchargement : {url}")


def done(name: str) -> bool:
    return (RAW / name / ".fait").exists()


def mark(name: str, n: int | str) -> None:
    (RAW / name / ".fait").write_text(str(n), encoding="utf-8")
    print(f"  {name} : {n}")


def kaggle(name: str) -> None:
    out = RAW / name
    if done(name):
        return
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(KAGGLE_PY), "-m", "kaggle", "datasets", "download", "-d", KAGGLE[name], "-p", str(out), "--unzip"],
                   check=True)
    mark(name, sum(1 for p in out.rglob("*") if p.is_file()))


def hf_telephone() -> None:
    """Moteurs enregistrés au téléphone (Hugging Face, RashmiKarunarathne/MyDataSet, sans licence déclarée)."""
    name = "hf_telephone"
    if done(name):
        return
    from huggingface_hub import snapshot_download
    snapshot_download("RashmiKarunarathne/MyDataSet", repo_type="dataset", local_dir=RAW / name)
    mark(name, sum(1 for p in (RAW / name).rglob("*.wav")))


def fsd50k() -> None:
    name = "fsd50k"
    if done(name):
        return
    from huggingface_hub import hf_hub_download
    out = RAW / name
    rows = []
    for split in ("dev", "eval"):
        p = hf_hub_download("Fhrozen/FSD50k", f"labels/{split}.csv", repo_type="dataset", local_dir=out)
        with open(p, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                labels = set(r["labels"].split(","))
                keep = labels & FSD50K_LABELS
                if keep:
                    rows.append((split, r["fname"], sorted(keep)))
    per: dict[str, int] = {}
    chosen = []
    for split, fname, keep in rows:  # plafond par catégorie, en gardant tout ce qui touche au moteur
        motor = {"Engine", "Engine_starting", "Idling"} & set(keep)
        if motor or any(per.get(k, 0) < FSD50K_MAX_PAR_LABEL for k in keep):
            chosen.append((split, fname, keep))
            for k in keep:
                per[k] = per.get(k, 0) + 1
    with open(out / "choisis.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["split", "fname", "labels"])
        for split, fname, keep in chosen:
            w.writerow([split, fname, ",".join(keep)])

    def one(item):
        split, fname, _ = item
        try:
            hf_hub_download("Fhrozen/FSD50k", f"clips/{split}/{fname}.wav", repo_type="dataset", local_dir=out)
            return 1
        except Exception:
            return 0
    with ThreadPoolExecutor(8) as ex:
        n = sum(ex.map(one, chosen))
    mark(name, f"{n} extraits ; par catégorie {per}")


def esc50() -> None:
    name = "esc50"
    if done(name):
        return
    z = fetch("https://github.com/karolpiczak/ESC-50/archive/refs/heads/master.zip", RAW / name / "esc50.zip")
    with zipfile.ZipFile(z) as zf:
        zf.extractall(RAW / name)
    z.unlink()
    mark(name, sum(1 for p in (RAW / name).rglob("*.wav")))


def urbansound8k() -> None:
    """Seulement « engine_idling » et quelques bruits de rue (le reste de l'archive n'est pas extrait)."""
    name = "urbansound8k"
    if done(name):
        return
    t = fetch("https://zenodo.org/api/records/1203745/files/UrbanSound8K.tar.gz/content", RAW / name / "UrbanSound8K.tar.gz")
    keep_classes = {"5", "1", "2", "4", "7"}  # engine_idling, car_horn, children_playing, drilling, jackhammer
    meta = None
    with tarfile.open(t, "r:gz") as tf:
        for m in tf:
            if m.name.endswith("UrbanSound8K.csv"):
                tf.extract(m, RAW / name)
                meta = RAW / name / m.name
    ok = set()
    with open(meta, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["classID"] in keep_classes:
                ok.add(r["slice_file_name"])
    n = 0
    with tarfile.open(t, "r:gz") as tf:
        for m in tf:
            if Path(m.name).name in ok:
                tf.extract(m, RAW / name)
                n += 1
    t.unlink()
    mark(name, n)


def dcase_toycar() -> None:
    name = "dcase2020_toycar"
    if done(name):
        return
    z = fetch("https://zenodo.org/api/records/3678171/files/dev_data_ToyCar.zip/content", RAW / name / "ToyCar.zip")
    with zipfile.ZipFile(z) as zf:
        zf.extractall(RAW / name)
    z.unlink()
    mark(name, sum(1 for p in (RAW / name).rglob("*.wav")))


def github_villes() -> None:
    name = "villes_inclusives"
    if done(name):
        return
    z = fetch("https://github.com/amrrashed/Sound-Based-Vehicle-Diagnostics-Emergency-Signal-Recognition/archive/refs/heads/main.zip",
              RAW / name / "repo.zip")
    with zipfile.ZipFile(z) as zf:
        for m in zf.namelist():  # le dépôt contient des noms invalides sous Windows (« ... ») : on les saute
            if Path(m).name.strip(". ") or m.endswith("/"):
                try:
                    zf.extract(m, RAW / name)
                except OSError:
                    pass
    z.unlink()
    mark(name, sum(1 for p in (RAW / name).rglob("*") if p.suffix.lower() in {".wav", ".mp3", ".flac", ".ogg"}))


def audioset() -> None:
    name = "audioset"
    if done(name):
        return
    out = RAW / name
    seg = []
    for split in ("balanced_train_segments", "eval_segments", "unbalanced_train_segments"):
        p = fetch(AUDIOSET_CSV.format(split), out / f"{split}.csv")
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                continue
            parts = [x.strip() for x in line.split(",", 3)]
            ytid, start, end, labels = parts[0], float(parts[1]), float(parts[2]), parts[3].strip('"').split(",")
            hit = [AUDIOSET_LABELS[l] for l in labels if l in AUDIOSET_LABELS]
            if hit:
                seg.append((ytid, start, end, hit, labels))
    per: dict[str, int] = {}
    chosen = []
    for s in seg:  # les catégories rares (cliquetis) d'abord : elles sont toutes prises
        if any(per.get(h, 0) < AUDIOSET_MAX_PAR_LABEL for h in s[3]):
            chosen.append(s)
            for h in s[3]:
                per[h] = per.get(h, 0) + 1
    with open(out / "choisis.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ytid", "start", "end", "dalil_labels", "audioset_labels"])
        for ytid, start, end, hit, labels in chosen:
            w.writerow([ytid, start, end, ",".join(hit), ",".join(labels)])

    def one(s):
        ytid, start, end, hit, _ = s
        dest = out / "clips" / f"{ytid}_{int(start)}.wav"
        if dest.exists():
            return 1
        dest.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-x", "--audio-format", "wav",
                            "--download-sections", f"*{start}-{end}", "--postprocessor-args", "ffmpeg:-ac 1 -ar 16000",
                            "-o", str(dest.with_suffix(".%(ext)s")), f"https://www.youtube.com/watch?v={ytid}"],
                           capture_output=True, timeout=180)
        return int(r.returncode == 0 and dest.exists())
    with ThreadPoolExecutor(6) as ex:
        n = sum(ex.map(one, chosen))
    mark(name, f"{n} extraits sur {len(chosen)} ; par catégorie {per}")


SOURCES = {**{k: (lambda k=k: kaggle(k)) for k in KAGGLE}, "hf_telephone": hf_telephone, "fsd50k": fsd50k,
           "esc50": esc50, "urbansound8k": urbansound8k, "dcase2020_toycar": dcase_toycar,
           "villes_inclusives": github_villes, "audioset": audioset}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sources", nargs="*")
    ap.add_argument("--liste", action="store_true")
    a = ap.parse_args()
    if a.liste:
        print("\n".join(SOURCES))
        return
    for name in a.sources or list(SOURCES):
        print(f"== {name}", flush=True)
        try:
            SOURCES[name]()
        except Exception as e:  # une source en panne ne bloque pas les autres
            print(f"  ÉCHEC {name} : {e}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
