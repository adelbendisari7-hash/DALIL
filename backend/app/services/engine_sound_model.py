"""Modèle général des sons de moteur (carnet Kaggle 06_sons, 04/12/2026), en option.

Trois réponses pour une prise de 10 à 40 s, découpée en extraits de 5 s comme à l'entraînement :
- `moteur`   : probabilité que ce soit bien un bruit de moteur (et pas surtout la rue, le vent, une voix) ;
- `anomalie` : probabilité que le moteur sonne anormalement (sans empreinte de la voiture : avis général) ;
- `type`     : à quoi ressemble le bruit anormal (cliquetis, ratés, courroie…), les trois plus probables.

Le modèle (dossier ONNX `sound_model_path` : model.onnx, labels.json, réglages du spectrogramme) et ses dépendances
(onnxruntime, transformers) sont facultatifs : s'ils manquent, `available()` est faux et l'empreinte seule sert,
comme avant. Rien n'est gardé de l'enregistrement.
"""
from __future__ import annotations

import json
import logging
import threading
from pathlib import Path

import numpy as np

from ..config import get_settings
from .engine_sound import SR

log = logging.getLogger(__name__)
CLIP = int(SR * 5)
_LOCK = threading.Lock()
_STATE: dict = {}

# Libellés montrés au client (traduits par le site comme les autres textes du serveur)
TYPE_TEXT = {
    "cliquetis": "un cliquetis ou un cognement du moteur",
    "rates": "des ratés d'allumage (moteur qui tourne irrégulièrement)",
    "courroie": "une courroie qui patine ou siffle",
    "poussoirs": "des poussoirs ou culbuteurs qui claquent",
    "freins": "des freins usés qui frottent ou grincent",
    "manque_huile": "un moteur qui manque d'huile",
    "direction_assistee": "une pompe de direction assistée qui gémit",
    "batterie": "une batterie faible au démarrage",
    "allumage": "un défaut d'allumage au démarrage",
    "prise_air": "une prise d'air",
    "autre": "un autre bruit anormal",
}
TYPE_PARTS = {
    "cliquetis": ["bougies-allumage", "injecteurs"], "rates": ["bobine-allumage", "bougies-allumage", "injecteurs"],
    "courroie": ["courroie-accessoires", "galet-tendeur"], "poussoirs": ["joint-cache-culbuteurs"],
    "freins": ["plaquettes-avant", "disques-frein"], "manque_huile": ["huile-moteur", "filtre-huile"],
    "direction_assistee": ["pompe-direction"], "batterie": ["batterie", "demarreur"], "allumage": ["bobine-allumage", "bougies-allumage"],
}
NOT_ENGINE = "On entend surtout autre chose que le moteur (rue, vent, paroles) : recommencez plus près du moteur, au calme"


def _load() -> dict | None:
    with _LOCK:
        if "model" in _STATE:
            return _STATE["model"]
        folder = Path(get_settings().sound_model_path)
        model = None
        if (folder / "model.onnx").exists():
            try:
                import onnxruntime as ort
                from transformers import ASTFeatureExtractor
                labels = json.loads((folder / "labels.json").read_text(encoding="utf-8"))
                model = {"session": ort.InferenceSession(str(folder / "model.onnx"), providers=["CPUExecutionProvider"]),
                         "fe": ASTFeatureExtractor.from_pretrained(str(folder), local_files_only=True), "types": labels["types"],  # nosec B615
                         "version": labels.get("version")}
            except Exception as e:   # dépendance absente ou modèle illisible : l'empreinte seule sert
                log.warning("modèle des sons indisponible : %s", e)
        _STATE["model"] = model
        return model


def available() -> bool:
    return _load() is not None


def clips(x: np.ndarray) -> list[np.ndarray]:
    out = [x[i:i + CLIP] for i in range(0, len(x) - CLIP + 1, CLIP)]
    return out or [np.tile(x, int(np.ceil(CLIP / max(1, len(x)))))[:CLIP]]


def analyse(x: np.ndarray) -> dict | None:
    """x : signal mono à 16 kHz (déjà décodé et contrôlé par engine_sound)."""
    m = _load()
    if m is None:
        return None
    feats = m["fe"]([c.astype(np.float32) for c in clips(x)], sampling_rate=SR, return_tensors="np")["input_values"]
    mot, anom, typ = m["session"].run(None, {"input_values": feats.astype(np.float32)})
    p_type = typ.mean(axis=0)
    order = np.argsort(-p_type)[:3]
    top = [{"type": m["types"][i], "p": round(float(p_type[i]), 2), "text": TYPE_TEXT.get(m["types"][i], m["types"][i]),
            "parts": TYPE_PARTS.get(m["types"][i], [])} for i in order]
    return {"moteur": round(float(np.mean(mot)), 2), "anomalie": round(float(np.mean(anom)), 2),
            "anomalie_max": round(float(np.max(anom)), 2), "types": top, "version": m["version"], "extraits": len(feats)}
