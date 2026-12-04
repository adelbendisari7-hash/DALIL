"""Assemble le modèle des sons (méthode A du carnet Kaggle 06b_sons_A) en un seul ONNX pour le serveur.

AST figé (MIT/ast-finetuned-audioset-10-10-0.4593, moyenne de la dernière couche) suivi des trois régressions
logistiques apprises sur Kaggle (normalisation comprise) : mêmes entrées et sorties que ce qu'attend
backend/app/services/engine_sound_model.py (input_values [b, 1024, 128] -> moteur, anomalie, type).

    python ml/audio/exporter_sons_onnx.py --tetes ml/kaggle/_outputs/06b_sons_A/sons_tetes_A.json

L'export se fait sur CPU, en attention « eager », GELU de PyTorch : rien ne dépend d'un noyau CUDA. Contrôle à la fin :
les 8 extraits de test notés par Kaggle doivent donner les mêmes probabilités (à l'arrondi du calcul en fp16 près).
"""
from __future__ import annotations

import argparse
import json
import time
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ml" / "artifacts" / "sons" / "sons_onnx"
CLIPS = ROOT / "data" / "processed" / "sons" / "clips"


def read(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


def build(heads: dict):
    import torch
    import torch.nn as nn
    from transformers import ASTModel

    types = heads["types"]

    def lin(h):
        mean, scale = torch.tensor(h["mean"]), torch.tensor(h["scale"])
        w = torch.tensor(h["coef"], dtype=torch.float32) / scale       # normalisation repliée dans les poids
        b = torch.tensor(h["intercept"], dtype=torch.float32) - (w * mean).sum(1)
        layer = nn.Linear(w.shape[1], w.shape[0])
        layer.weight.data, layer.bias.data = w, b
        return layer

    class SonsA(nn.Module):
        def __init__(self):
            super().__init__()
            self.enc = ASTModel.from_pretrained(heads["model_id"], attn_implementation="eager")
            for m in self.enc.modules():          # au cas où un noyau du Hub aurait remplacé GELU
                if "GELU" in type(m).__name__:
                    m.forward = lambda x: nn.functional.gelu(x)
            self.mot, self.anom, self.typ = lin(heads["moteur"]), lin(heads["anomalie"]), lin(heads["type"])
            idx = torch.zeros(len(heads["type"]["classes"]), len(types))
            for j, c in enumerate(heads["type"]["classes"]):
                idx[j, c] = 1.0
            self.register_buffer("place", idx)    # classes vues à l'entraînement -> liste complète des types

        def forward(self, input_values):
            h = self.enc(input_values=input_values).last_hidden_state.mean(1)
            return (torch.sigmoid(self.mot(h)).squeeze(-1), torch.sigmoid(self.anom(h)).squeeze(-1),
                    torch.softmax(self.typ(h), -1) @ self.place)

    return SonsA().eval()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tetes", type=Path, default=ROOT / "ml/kaggle/_outputs/06b_sons_A/sons_tetes_A.json")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    import torch
    from transformers import ASTFeatureExtractor

    heads = json.loads(a.tetes.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    net = build(heads)
    with torch.no_grad():
        torch.onnx.export(net, (torch.zeros(1, 1024, 128),), str(a.out / "model.onnx"), input_names=["input_values"],
                          output_names=["moteur", "anomalie", "type"], dynamic_axes={"input_values": {0: "b"}},
                          opset_version=17, dynamo=False)
    fe = ASTFeatureExtractor.from_pretrained(heads["model_id"])
    fe.save_pretrained(a.out)
    (a.out / "labels.json").write_text(json.dumps(
        {"types": heads["types"], "model_id": heads["model_id"], "methode": "A_fige",
         "version": "sons-ast-fige-" + time.strftime("%Y%m%d")}, ensure_ascii=False), encoding="utf-8")

    import onnxruntime as ort
    sess = ort.InferenceSession(str(a.out / "model.onnx"), providers=["CPUExecutionProvider"])
    chk = heads["controle"]
    x = fe([read(CLIPS / f"{c}.wav") for c in chk["clip_id"]], sampling_rate=16000, return_tensors="np")["input_values"]
    mot, anom, typ = sess.run(None, {"input_values": x.astype(np.float32)})
    ecart = max(np.abs(mot - chk["moteur"]).max(), np.abs(anom - chk["anomalie"]).max(), np.abs(typ - chk["type"]).max())
    print("moteur", np.round(mot, 2), "\nanomalie", np.round(anom, 2), "\nécart maximal avec Kaggle", round(float(ecart), 4))
    if ecart > 0.05:
        raise SystemExit("l'ONNX assemblé ne retrouve pas les probabilités de Kaggle")
    print("modèle écrit dans", a.out, [p.name for p in a.out.iterdir()])


if __name__ == "__main__":
    main()
