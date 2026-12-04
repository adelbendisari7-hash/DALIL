"""Modèle général des sons (04/12/2026) : à partir du jeu rassemblé (ml/audio/assembler_sons.py).

    python ml/audio/entrainer_sons.py vecteurs      # vecteurs AST de chaque extrait (cache, reprend où il s'est arrêté)
    python ml/audio/entrainer_sons.py entrainer     # trois classifieurs, réglés sur `val`, mesurés sur `test`

Trois questions, dans l'ordre où l'application les pose :
1. `moteur`   : est-ce bien un bruit de moteur ou de voiture (et pas la rue, le vent, une voix) ?
2. `anomalie` : ce moteur sonne-t-il normal ou anormal ?
3. `type`     : à quoi ressemble le bruit anormal (cliquetis, ratés, courroie, freins…) ?

Vecteurs : Audio Spectrogram Transformer pré-entraîné sur AudioSet (MIT/ast-finetuned-audioset-10-10-0.4593), moyenne
des jetons de la dernière couche (768 nombres par extrait de 5 s). Classifieurs : régression logistique équilibrée,
C choisi sur `val`. `test` (vrais enregistrements seulement) n'est regardé qu'une fois, à la fin. La voiture miniature de
DCASE est mesurée à part (la méthode reconnaît-elle une anomalie sur une machine qu'elle n'a jamais entendue ?).
Résultats : ml/results/sons-<date>.json ; modèle : ml/artifacts/sons/modele_sons.joblib (local).
"""
from __future__ import annotations

import csv
import json
import sys
import wave
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SONS = ROOT / "data" / "processed" / "sons"
CACHE = SONS / "vecteurs_ast.npz"
ART = ROOT / "ml" / "artifacts" / "sons"
RESULTS = ROOT / "ml" / "results"
MODEL_ID = "MIT/ast-finetuned-audioset-10-10-0.4593"
MIN_PAR_TYPE = 30           # type de panne gardé s'il a au moins ce nombre d'extraits d'entraînement


def manifest() -> list[dict]:
    return list(csv.DictReader(open(SONS / "manifeste.csv", encoding="utf-8")))


def read(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


def vecteurs() -> None:
    import torch
    from transformers import ASTFeatureExtractor, ASTModel
    rows = manifest()
    done = dict(np.load(CACHE, allow_pickle=True)) if CACHE.exists() else {}
    have = {str(k) for k in done.get("ids", [])}
    ids, vecs = list(done.get("ids", [])), list(done.get("vecs", []))
    todo = [r for r in rows if r["clip_id"] not in have]
    print(f"{len(have)} déjà calculés, {len(todo)} à calculer", flush=True)
    fe = ASTFeatureExtractor.from_pretrained(MODEL_ID)
    model = ASTModel.from_pretrained(MODEL_ID).eval()
    torch.set_num_threads(max(1, torch.get_num_threads()))
    B = 16
    for i in range(0, len(todo), B):
        batch = todo[i:i + B]
        audio = [read(SONS / "clips" / f"{r['clip_id']}.wav") for r in batch]
        inp = fe(audio, sampling_rate=16000, return_tensors="pt")
        with torch.no_grad():
            h = model(**inp).last_hidden_state.mean(dim=1).numpy()
        ids += [r["clip_id"] for r in batch]
        vecs += list(h.astype(np.float32))
        if (i // B) % 50 == 0 or i + B >= len(todo):
            np.savez(CACHE, ids=np.array(ids), vecs=np.array(vecs))
            print(f"  {len(ids)} / {len(rows)}", flush=True)


def _fit(Xtr, ytr, Xva, yva, metric):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    best = None
    for C in (0.01, 0.03, 0.1, 0.3, 1.0):
        m = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=3000, class_weight="balanced"))
        m.fit(Xtr, ytr)
        s = metric(m, Xva, yva)
        if best is None or s > best[0]:
            best = (s, C, m)
    return best


def entrainer() -> None:
    from sklearn.metrics import balanced_accuracy_score, roc_auc_score
    rows = manifest()
    z = np.load(CACHE, allow_pickle=True)
    vec = {str(k): v for k, v in zip(z["ids"], z["vecs"])}
    rows = [r for r in rows if r["clip_id"] in vec]
    X = lambda rs: np.array([vec[r["clip_id"]] for r in rs])
    part = lambda rs, s: [r for r in rs if r["split"] == s]
    real = [r for r in rows if r["source"] != "dcase_toycar"]
    bal = lambda m, X_, y: balanced_accuracy_score(y, m.predict(X_))
    out: dict = {"date": datetime.now(timezone.utc).isoformat(timespec="minutes"), "vecteurs": MODEL_ID,
                 "extraits": len(rows)}
    models = {}

    # 1. moteur ou non
    def y1(rs): return np.array([int(r["etat"] != "fond") for r in rs])
    tr, va, te = part(real, "train"), part(real, "val"), part(real, "test")
    s, C, m = _fit(X(tr), y1(tr), X(va), y1(va), bal)
    out["moteur"] = {"C": C, "val_bal_acc": round(s, 3), "test_bal_acc": round(bal(m, X(te), y1(te)), 3),
                     "test_n": len(te)}
    models["moteur"] = m

    # 2. normal ou anormal (moteurs dont l'état est connu)
    known = [r for r in real if r["etat"] in {"normal", "anormal"}]
    tr, va, te = part(known, "train"), part(known, "val"), part(known, "test")
    def y2(rs): return np.array([int(r["etat"] == "anormal") for r in rs])
    auc = lambda m, X_, y: roc_auc_score(y, m.predict_proba(X_)[:, 1])
    s, C, m = _fit(X(tr), y2(tr), X(va), y2(va), auc)
    p = m.predict_proba(X(te))[:, 1]
    per_src = {}
    for src in sorted({r["source"] for r in te}):
        idx = [i for i, r in enumerate(te) if r["source"] == src]
        ys = y2(te)[idx]
        per_src[src] = {"n": len(idx), "auc": round(roc_auc_score(ys, p[idx]), 3) if len(set(ys)) > 1 else None,
                        "justes": round(float(np.mean((p[idx] > 0.5) == ys)), 3)}
    out["anomalie"] = {"C": C, "val_auc": round(s, 3), "test_auc": round(roc_auc_score(y2(te), p), 3),
                       "test_bal_acc": round(balanced_accuracy_score(y2(te), p > 0.5), 3), "test_n": len(te),
                       "test_par_source": per_src}
    models["anomalie"] = m

    # 3. type de bruit anormal
    ab = [r for r in real if r["etat"] == "anormal" and r["type"] not in {"multiple"}]
    counts = Counter(r["type"] for r in part(ab, "train"))
    keep = {t for t, n in counts.items() if n >= MIN_PAR_TYPE}
    lab = lambda r: r["type"] if r["type"] in keep else "autre"
    tr, va, te = part(ab, "train"), part(ab, "val"), part(ab, "test")
    ytr, yva, yte = [lab(r) for r in tr], [lab(r) for r in va], [lab(r) for r in te]
    s, C, m = _fit(X(tr), ytr, X(va), yva, bal)
    proba = m.predict_proba(X(te))
    order = m.classes_[np.argsort(-proba, axis=1)]
    top1 = float(np.mean([o[0] == y for o, y in zip(order, yte)]))
    top3 = float(np.mean([y in o[:3] for o, y in zip(order, yte)]))
    per_type = {t: round(float(np.mean([o[0] == y for o, y in zip(order, yte) if y == t])), 2)
                for t in sorted(set(yte))}
    out["type"] = {"C": C, "classes": sorted(m.classes_.tolist()), "train_par_type": dict(counts), "val_bal_acc": round(s, 3),
                   "test_top1": round(top1, 3), "test_top3": round(top3, 3), "test_n": len(te),
                   "test_top1_par_type": per_type, "test_par_type": dict(Counter(yte))}
    models["type"] = m

    # Voiture miniature (DCASE) : anomalie sur une machine jamais entendue, sans réentraînement
    toy = [r for r in rows if r["source"] == "dcase_toycar" and r["split"] == "test"]
    if toy:
        pt = models["anomalie"].predict_proba(X(toy))[:, 1]
        out["dcase_miniature_sans_reentrainement_auc"] = round(roc_auc_score(y2(toy), pt), 3)

    ART.mkdir(parents=True, exist_ok=True)
    joblib.dump({"models": models, "vecteurs": MODEL_ID, "version": f"sons-ast-lr-{datetime.now(timezone.utc):%Y%m%d}",
                 "classes_type": out["type"]["classes"]}, ART / "modele_sons.joblib")
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"sons-{datetime.now(timezone.utc):%Y%m%d-%H%M}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                                                   encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"vecteurs": vecteurs, "entrainer": entrainer}[sys.argv[1]]()
