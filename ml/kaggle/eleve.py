"""« Élève » (25/12/2026) : un petit modèle français apprend à trouver la pièce depuis la question seule.

S'exécute sur Kaggle (2 GPU T4) dans le carnet 08_eleve : un apprentissage par carte, en même temps. Entrée : jeu privé
« dalil-eleve » (ml/preparer_eleve.py). Sortie : un dossier ONNX par élève, lisible par OnnxEncoderClassifier (application),
et ses probabilités sur val et dev, pour choisir le meilleur mélange sans réapprendre.

    python eleve.py --modele almanach/camembertv2-base --nom v2 --adaptation 1 --epoques 4

--adaptation : passes de lecture libre du corpus des forums avant d'apprendre les pannes (mots masqués) ; seulement pour un
modèle qui sait deviner un mot masqué (camembertv2, pas camembertav2).
"""
import argparse
import gzip
import json
import math
import os
import random
import re
import shutil
import time
import unicodedata
from collections import Counter

import numpy as np
import torch
from transformers import (AutoModelForMaskedLM, AutoModelForSequenceClassification, AutoTokenizer,
                          DataCollatorForLanguageModeling, get_linear_schedule_with_warmup)

MAX_LEN = 256   # changé par --longueur ; un message de forum sur cinq dépasse 256 (mesuré le 28/12/2026)
CARTE = "cuda" if torch.cuda.is_available() else "cpu"
TMP, SORTIE = os.environ.get("ELEVE_TMP", "/tmp"), os.environ.get("ELEVE_SORTIE", "/kaggle/working")


def precision():
    """Calcul en demi-précision sur la carte ; normal sur un processeur (essai du code)."""
    return torch.autocast("cuda", dtype=torch.float16, enabled=CARTE == "cuda")


def lire(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def lire_corpus(dossier):
    """Kaggle décompresse les .gz en les recevant : corpus.txt là-bas, corpus.txt.gz sur le PC."""
    for racine, _, fichiers in os.walk(dossier):
        for nom in fichiers:
            if nom.startswith("corpus.txt"):
                ouvrir = gzip.open if nom.endswith(".gz") else open
                with ouvrir(os.path.join(racine, nom), "rt", encoding="utf-8") as f:
                    return f.read().split("\n")
    raise SystemExit(f"corpus absent de {dossier}")


def bruiter(texte, rnd):
    """Écrit le texte comme sur un téléphone : sans accents, sans ponctuation, avec une faute de frappe de temps en temps."""
    if rnd.random() < 0.6:
        texte = "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c))
    if rnd.random() < 0.6:
        texte = texte.lower()
    if rnd.random() < 0.5:
        texte = re.sub(r"\s+", " ", re.sub(r"[.,;:!?'’()-]", " ", texte)).strip()
    mots = texte.split(" ")
    for i, m in enumerate(mots):
        if len(m) > 4 and rnd.random() < 0.05:
            k = rnd.randrange(1, len(m) - 1)
            mots[i] = rnd.choice([m[:k] + m[k + 1:], m[:k] + m[k] + m[k:], m[:k] + m[k + 1] + m[k] + m[k + 2:]])
    return " ".join(mots)


def lots_par_longueur(longueurs, taille, rnd):
    """Lots de textes de longueurs voisines : deux fois moins de remplissage."""
    ordre = list(range(len(longueurs)))
    rnd.shuffle(ordre)
    blocs = [sorted(ordre[i:i + taille * 50], key=lambda k: longueurs[k]) for i in range(0, len(ordre), taille * 50)]
    lots = [b[i:i + taille] for b in blocs for i in range(0, len(b), taille)]
    rnd.shuffle(lots)
    return lots


def portions(lot, longueurs, grand=1):
    """Coupe un lot en portions que la carte peut garder en mémoire : la mémoire suit nombre x longueur². 32 textes de 256
    jetons passent avec les deux modèles ; 32 textes de 512 débordent avec camembertav2 (arrêt du 28/12/2026). grand : combien de fois
    plus de mémoire qu'un modèle « base » (modèles « large », 24 couches : 4)."""
    n = max(1, int(32 * 256 ** 2 / grand // max(256, max(longueurs[i] for i in lot)) ** 2))
    return [lot[i:i + n] for i in range(0, len(lot), n)]


def adapter(modele_id, corpus, passes, sortie, graine, lr=5e-5, taille=32, max_minutes=170, garder=None):
    """Lecture libre du corpus (mots masqués) : le modèle apprend le vocabulaire des pannes avant de les classer."""
    tok = AutoTokenizer.from_pretrained(modele_id)
    m = AutoModelForMaskedLM.from_pretrained(modele_id).to(CARTE).train()
    textes = [x for x in lire_corpus(corpus) if len(x) > 80][:garder]
    print(len(textes), "textes pour l'adaptation", flush=True)
    ids = []
    for i in range(0, len(textes), 2000):   # morceaux de MAX_LEN jetons : une longue discussion en donne plusieurs
        for x in tok(textes[i:i + 2000], add_special_tokens=False)["input_ids"]:
            ids += [x[k:k + MAX_LEN - 2] for k in range(0, len(x), MAX_LEN - 2) if len(x) - k > 24]
    rnd = random.Random(graine)
    collator = DataCollatorForLanguageModeling(tok, mlm_probability=0.15)
    n_pas = math.ceil(len(ids) / taille) * passes
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.01)
    sched = get_linear_schedule_with_warmup(opt, n_pas // 20, n_pas)
    ech = torch.amp.GradScaler("cuda", enabled=CARTE == "cuda")
    t0, pas, cumul = time.time(), 0, 0.0
    print(len(ids), "morceaux,", n_pas, "pas", flush=True)
    for _ in range(passes):
        for lot in lots_par_longueur([len(x) for x in ids], taille, rnd):
            b = collator([{"input_ids": [tok.cls_token_id, *ids[k], tok.sep_token_id]} for k in lot])
            b = {k: v.to(CARTE) for k, v in b.items()}
            with precision():
                perte = m(**b).loss
            ech.scale(perte).backward()
            ech.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            ech.step(opt); ech.update(); opt.zero_grad(); sched.step()
            pas += 1
            cumul += perte.item()
            if pas % 500 == 0:
                print(f"adaptation {pas}/{n_pas} perte {cumul / 500:.3f} ({(time.time() - t0) / 60:.0f} min)", flush=True)
                cumul = 0.0
            if time.time() - t0 > max_minutes * 60:
                break
    m.save_pretrained(sortie); tok.save_pretrained(sortie)
    del m, opt
    torch.cuda.empty_cache()
    return sortie


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", required=True)
    ap.add_argument("--nom", required=True)
    ap.add_argument("--adaptation", type=int, default=0)
    ap.add_argument("--epoques", type=int, default=4)
    ap.add_argument("--lr", type=float, default=4e-5)
    ap.add_argument("--taille", type=int, default=32)
    ap.add_argument("--graine", type=int, default=13)
    ap.add_argument("--equilibre", type=float, default=0.25, help="0 = fréquences des forums, 1 = toutes les pièces à égalité")
    ap.add_argument("--poids_min", type=float, default=0.0, help="0.45 = sans les étiquettes « probables » (comparaison)")
    ap.add_argument("--bruit", type=float, default=0.0, help="part des textes réécrits à chaque époque comme sur un téléphone")
    ap.add_argument("--longueur", type=int, default=256, help="jetons lus par texte (question entière : 512)")
    ap.add_argument("--grand", type=float, default=1, help="mémoire par texte, en multiple d'un modèle « base » (« large » : 4)")
    ap.add_argument("--essai", type=int, default=0, help="essai du code sur N textes")
    a = ap.parse_args()
    global MAX_LEN
    entree = next(r for r, _, f in os.walk(os.environ.get("ELEVE_ENTREE", "/kaggle/input")) if "train.jsonl" in f and "pieces.json" in f)
    sortie = f"{SORTIE}/{a.nom}"
    os.makedirs(sortie, exist_ok=True)
    random.seed(a.graine); np.random.seed(a.graine); torch.manual_seed(a.graine)
    pieces = [p["slug"] for p in json.load(open(f"{entree}/pieces.json", encoding="utf-8"))]
    classes = pieces + ["autre"]
    rang = {p: i for i, p in enumerate(classes)}
    train, val = lire(f"{entree}/train.jsonl"), lire(f"{entree}/val.jsonl")
    dev = [{"texte": d["text"], "attendu": d["expect"]} for d in lire(f"{entree}/dev.jsonl") if d.get("text") and d.get("expect")]

    train = [r for r in train if r["poids"] >= a.poids_min]
    if a.essai:
        train, val, dev = train[:a.essai], (val or train)[:40], dev[:20]

    def cible(r):
        v = np.zeros(len(classes), dtype=np.float32)
        for p, x in r["cible"].items():
            v[rang[p]] = x
        return v / v.sum()

    principale = lambda r: max(r["cible"], key=r["cible"].get)  # noqa: E731
    compte = Counter(principale(r) for r in train)
    moyenne = len(train) / len(compte)
    for r in train:   # les pièces rares comptent un peu plus, sans dépasser 4 fois
        r["w"] = r["poids"] * min(4.0, (moyenne / compte[principale(r)]) ** a.equilibre)
    base = a.modele
    if a.adaptation:   # avant de changer la longueur : la lecture libre se fait par morceaux de 256
        base = adapter(a.modele, entree, a.adaptation, f"{TMP}/{a.nom}_adapte", a.graine,
                       garder=a.essai // 8 or None)
    MAX_LEN = a.longueur
    tok = AutoTokenizer.from_pretrained(base)
    m = AutoModelForSequenceClassification.from_pretrained(base, num_labels=len(classes), id2label=dict(enumerate(classes)),
                                                           label2id=rang).to(CARTE)
    enc = tok([r["texte"] for r in train], truncation=True, max_length=MAX_LEN)["input_ids"]
    cibles, poids = np.stack([cible(r) for r in train]), np.array([r["w"] for r in train], dtype=np.float32)
    print(f"{len(train)} textes, {len(val)} de validation, {len(dev)} dev, {len(compte)} pièces présentes", flush=True)

    @torch.no_grad()
    def predire(textes):
        m.eval()
        taille = 64 * 256 // max(256, MAX_LEN)
        out = []
        for i in range(0, len(textes), taille):
            b = tok(textes[i:i + taille], truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt").to(CARTE)
            with precision():
                out.append(m(**b).logits.float().cpu().numpy())
        m.train()
        return np.concatenate(out)

    def haut(logits, attendus, k):
        idx = np.argsort(-logits, 1)[:, :k]
        return round(float(np.mean([any(classes[j] in s for j in row) for row, s in zip(idx, attendus)])), 4)

    attendus_val, attendus_dev = [{principale(r)} for r in val], [set(d["attendu"]) for d in dev]
    groupe = np.array([{"confirmee": "questions"}.get(r["origine"], r["origine"] if r["origine"][:3] in ("dz_", "ar_") else "resumes")
                       for r in val])   # réécritures en darija et en arabe : notées à part

    def mesurer():
        lv, ld = predire([r["texte"] for r in val]), predire([d["texte"] for d in dev])
        g = {k: np.where(groupe == k)[0] for k in dict.fromkeys(groupe)}
        res = {f"{k}_top{n}": haut(lv[i], [attendus_val[j] for j in i], n) for k, i in g.items() if len(i) for n in (1, 3)}
        res.update(dev_top1=haut(ld, attendus_dev, 1), dev_top3=haut(ld, attendus_dev, 3))
        return res, lv, ld

    # vitesse d'apprentissage plus faible pour les couches du bas, qui savent déjà le français
    n_couches = m.config.num_hidden_layers
    groupes = {}
    for nom, p in m.named_parameters():
        couche = n_couches + 1
        if "embeddings" in nom:
            couche = 0
        elif m2 := re.search(r"\.layers?\.(\d+)\.", nom):   # « layers » : famille ModernBERT (mmBERT)
            couche = int(m2.group(1)) + 1
        wd = 0.0 if nom.endswith("bias") or "LayerNorm" in nom else 0.01
        groupes.setdefault((couche, wd), []).append(p)
    opt = torch.optim.AdamW([{"params": ps, "lr": a.lr * 0.9 ** (n_couches + 1 - c), "weight_decay": wd}
                             for (c, wd), ps in groupes.items()])
    n_pas = math.ceil(len(train) / a.taille) * a.epoques
    sched = get_linear_schedule_with_warmup(opt, n_pas // 15, n_pas)
    ech, rnd = torch.amp.GradScaler("cuda", enabled=CARTE == "cuda"), random.Random(a.graine)
    historique, meilleur = [], -1.0
    for ep in range(a.epoques):
        t0, cumul = time.time(), 0.0
        if a.bruit:
            enc = tok([bruiter(r["texte"], rnd) if rnd.random() < a.bruit else r["texte"] for r in train],
                      truncation=True, max_length=MAX_LEN)["input_ids"]
        longueurs = [len(x) for x in enc]
        lots = lots_par_longueur(longueurs, a.taille, rnd)
        if ep == 0:   # le lot le plus long d'abord : un manque de mémoire se voit tout de suite, pas après des heures
            lots.insert(0, lots.pop(max(range(len(lots)), key=lambda j: len(lots[j]) * max(longueurs[i] for i in lots[j]))))
        for k, lot in enumerate(lots):
            total = float(poids[lot].sum())
            for part in portions(lot, longueurs, a.grand):   # même correction que le lot entier, en plusieurs calculs
                b = tok.pad({"input_ids": [enc[i] for i in part]}, return_tensors="pt").to(CARTE)
                y, w = torch.tensor(cibles[part]).to(CARTE), torch.tensor(poids[part]).to(CARTE)
                with precision():
                    logits = m(**b).logits
                perte = -(torch.log_softmax(logits.float(), -1) * y).sum(-1)
                perte = (perte * w).sum() / total
                ech.scale(perte).backward()
                cumul += perte.item()
            ech.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            ech.step(opt); ech.update(); opt.zero_grad(); sched.step()
            if k % 500 == 499:
                print(f"{a.nom} époque {ep} pas {k + 1} perte {cumul / 500:.3f}", flush=True)
                cumul = 0.0
        res, lv, ld = mesurer()
        historique.append({"epoque": ep, **res, "minutes": round((time.time() - t0) / 60, 1)})
        print(a.nom, historique[-1], flush=True)
        note = np.mean([v for c, v in res.items()])
        if note > meilleur:   # on garde la meilleure époque
            meilleur = note
            m.save_pretrained(f"{TMP}/{a.nom}_hf"); tok.save_pretrained(f"{TMP}/{a.nom}_hf")
            np.savez_compressed(f"{sortie}/logits.npz", val=lv.astype(np.float16), dev=ld.astype(np.float16))
    # Les poids d'abord, en demi-précision : un export ONNX raté ne doit pas perdre des heures d'apprentissage.
    AutoModelForSequenceClassification.from_pretrained(f"{TMP}/{a.nom}_hf", dtype=torch.float16).save_pretrained(f"{sortie}/hf")
    tok.save_pretrained(f"{sortie}/hf")
    exporter(f"{TMP}/{a.nom}_hf", sortie, tok, classes, a, historique, dev, attendus_dev, val, attendus_val, haut)


def exporter(hf, sortie, tok, classes, a, historique, dev, attendus_dev, val, attendus_val, haut):
    """ONNX, puis version int8 gardée seulement si elle ne perd rien d'important."""
    import onnxruntime as ort
    from onnxruntime.quantization import QuantType, quantize_dynamic
    m = AutoModelForSequenceClassification.from_pretrained(hf, attn_implementation="eager").eval()

    class Logits(torch.nn.Module):
        def __init__(self, m):
            super().__init__()
            self.m = m

        def forward(self, input_ids, attention_mask):
            return self.m(input_ids=input_ids, attention_mask=attention_mask).logits

    ex = tok(["le volant tremble quand je freine"], return_tensors="pt")
    axes = {"input_ids": {0: "b", 1: "t"}, "attention_mask": {0: "b", 1: "t"}, "logits": {0: "b"}}
    torch.onnx.export(Logits(m), (ex["input_ids"], ex["attention_mask"]), f"{sortie}/model.onnx",
                      input_names=["input_ids", "attention_mask"], output_names=["logits"], dynamic_axes=axes,
                      opset_version=17, dynamo=False)
    tok.save_pretrained(sortie)
    quantize_dynamic(f"{sortie}/model.onnx", f"{TMP}/{a.nom}.int8.onnx", weight_type=QuantType.QInt8)
    essai = [(d["texte"], s) for d, s in zip(dev, attendus_dev)] + [(r["texte"], s) for r, s in list(zip(val, attendus_val))[:400]]

    def passer(chemin):
        s = ort.InferenceSession(chemin, providers=["CPUExecutionProvider"])
        out = []
        for t, _ in essai:
            e = tok([t], truncation=True, max_length=MAX_LEN, return_tensors="np")
            out.append(s.run(None, {k: e[k].astype(np.int64) for k in ("input_ids", "attention_mask")})[0][0])
        return np.stack(out)

    plein, int8 = passer(f"{sortie}/model.onnx"), passer(f"{TMP}/{a.nom}.int8.onnx")
    s = [x for _, x in essai]
    notes = {"fp32": (haut(plein, s, 1), haut(plein, s, 3)), "int8": (haut(int8, s, 1), haut(int8, s, 3)),
             "ecart_moyen": round(float(np.abs(plein - int8).mean()), 4)}
    leger = notes["int8"][0] >= notes["fp32"][0] - 0.005 and notes["int8"][1] >= notes["fp32"][1] - 0.005
    if leger:
        shutil.move(f"{TMP}/{a.nom}.int8.onnx", f"{sortie}/model.onnx")
    meta = {"target": "part", "labels": classes, "version": f"eleve-{a.nom}-{time.strftime('%Y%m%d')}", "max_length": MAX_LEN,
            "model_id": a.modele, "options": vars(a), "historique": historique, "onnx": notes,
            "quantization": "int8 dynamique" if leger else "non"}
    json.dump(meta, open(f"{sortie}/labels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    shutil.rmtree(f"{sortie}/hf", ignore_errors=True)   # l'export a réussi
    print(a.nom, "ONNX", notes, "taille", round(os.path.getsize(f"{sortie}/model.onnx") / 1e6), "Mo", flush=True)


if __name__ == "__main__":
    main()
