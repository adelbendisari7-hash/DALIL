"""« Votre moteur sonne-t-il comme d'habitude ? » (04/12/2026)

Le client enregistre sa voiture quand elle va bien (2 à 3 prises de 10 à 30 s, toujours au même endroit et dans le même
état : ralenti moteur chaud, ou environ 2 000 tr/min). DALIL en garde une **empreinte** (spectre moyen par bande et
régularité du son), jamais l'enregistrement. Plus tard, une nouvelle prise est comparée à cette empreinte : si le son
s'en écarte plus que les prises de référence entre elles, DALIL le signale et dit où (grave, médium, aigu, régularité).

Un changement de son est une raison de faire vérifier la voiture, pas un diagnostic. Méthode volontairement simple et
explicable (numpy seulement) : elle marche dès le premier jour, sans jeu de données. Le format attendu est un WAV PCM
16 bits (le navigateur l'encode lui-même, voir frontend/lib/recorder.ts).
"""
from __future__ import annotations

import io
import wave

import numpy as np

SR = 16000
N_FFT = 1024
HOP = 512
N_BANDS = 40
FMIN, FMAX = 50.0, 7600.0
MIN_S, MAX_S = 8.0, 40.0
STATES = ("ralenti", "accelere")
FEATURES_VERSION = 1

# Zones de fréquence (Hz) et ce qu'un changement y suggère le plus souvent
ZONES = [
    ("grave", 50, 250, "Grondement ou vibrations plus forts : échappement, supports moteur, roulement.",
     ["silencieux", "support-moteur", "roulements-roue"]),
    ("medium_bas", 250, 1000, "Bruit sourd ou cognement plus marqué dans le moteur : à faire écouter par un mécanicien.",
     ["support-moteur"]),
    ("medium", 1000, 3000, "Claquements ou cliquetis plus marqués : poussoirs, injecteurs, cliquetis d'allumage.",
     ["injecteurs", "bougies-allumage"]),
    ("aigu", 3000, 7600, "Son aigu nouveau (sifflement, couinement) : courroie d'accessoires, galet tendeur, turbo.",
     ["courroie-accessoires", "galet-tendeur", "turbocompresseur"]),
]
IRREGULAR_HINT = ("Moteur moins régulier qu'à l'habitude (à-coups, ratés) : allumage, injection ou prise d'air.",
                  ["bobine-allumage", "bougies-allumage", "injecteurs"])


class SoundError(ValueError):
    """Message montré au client (traduit par le site)."""


def decode_wav(data: bytes) -> tuple[np.ndarray, int]:
    try:
        with wave.open(io.BytesIO(data)) as w:
            ch, width, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            raw = w.readframes(n)
    except (wave.Error, EOFError):
        raise SoundError("Enregistrement illisible (format WAV attendu)")
    if width != 2 or sr < 8000:
        raise SoundError("Enregistrement illisible (format WAV attendu)")
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x[: len(x) // ch * ch].reshape(-1, ch).mean(axis=1)
    return x, sr


def resample(x: np.ndarray, sr: int) -> np.ndarray:
    if sr == SR:
        return x
    n = int(round(len(x) * SR / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def check_quality(x: np.ndarray) -> None:
    dur = len(x) / SR
    if dur < MIN_S:
        raise SoundError("Enregistrement trop court : au moins 8 secondes")
    if dur > MAX_S + 5:
        raise SoundError("Enregistrement trop long : 40 secondes au plus")
    if float(np.sqrt(np.mean(x ** 2))) < 2e-3:
        raise SoundError("Enregistrement trop silencieux : rapprochez le téléphone du moteur")
    if float(np.mean(np.abs(x) > 0.99)) > 0.02:
        raise SoundError("Son saturé : éloignez un peu le téléphone du moteur")


def _mel_filters() -> tuple[np.ndarray, np.ndarray]:
    def hz2mel(f):
        return 2595 * np.log10(1 + f / 700)

    def mel2hz(m):
        return 700 * (10 ** (m / 2595) - 1)
    edges = mel2hz(np.linspace(hz2mel(FMIN), hz2mel(FMAX), N_BANDS + 2))
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)
    fb = np.zeros((N_BANDS, len(freqs)), dtype=np.float32)
    for i in range(N_BANDS):
        lo, c, hi = edges[i], edges[i + 1], edges[i + 2]
        fb[i] = np.clip(np.minimum((freqs - lo) / (c - lo), (hi - freqs) / (hi - c)), 0, None)
    return fb, edges[1:-1]


FB, CENTERS = _mel_filters()


def frames_db(x: np.ndarray) -> np.ndarray:
    """Énergie par bande (dB) pour chaque trame de 64 ms."""
    win = np.hanning(N_FFT).astype(np.float32)
    n = 1 + (len(x) - N_FFT) // HOP
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(n)[:, None]
    spec = np.abs(np.fft.rfft(x[idx] * win, axis=1)) ** 2
    return 10 * np.log10(spec @ FB.T + 1e-10)


def features(data: bytes) -> dict:
    """Empreinte d'une prise : forme du spectre (niveau global retiré : la distance au moteur ne compte pas) et
    régularité (variation d'une trame à l'autre, par bande)."""
    return features_of(signal(data))


def signal(data: bytes) -> np.ndarray:
    """WAV -> signal mono à 16 kHz, contrôlé (durée, silence, saturation)."""
    x, sr = decode_wav(data)
    x = resample(x, sr)
    check_quality(x)
    return x


def features_of(x: np.ndarray) -> dict:
    db = frames_db(x)
    shape = db - db.mean(axis=1, keepdims=True)
    flux = np.abs(np.diff(db, axis=0))
    return {"shape": shape.mean(axis=0).round(3).tolist(), "shape_std": shape.std(axis=0).round(3).tolist(),
            "flux": flux.mean(axis=0).round(3).tolist(), "seconds": round(len(x) / SR, 1), "v": FEATURES_VERSION}


def build_profile(takes: list[dict]) -> dict:
    """Empreinte de référence à partir de 2 prises ou plus : moyenne et écart entre prises."""
    if len(takes) < 2:
        raise SoundError("Il faut au moins 2 enregistrements de référence")
    sh = np.array([t["shape"] for t in takes])
    fl = np.array([t["flux"] for t in takes])
    return {"shape": sh.mean(axis=0).round(3).tolist(), "shape_spread": sh.std(axis=0).round(3).tolist(),
            "flux": fl.mean(axis=0).round(3).tolist(), "flux_spread": fl.std(axis=0).round(3).tolist(),
            "takes": len(takes), "v": FEATURES_VERSION}


def compare(profile: dict, take: dict) -> dict:
    """Score d'écart (environ 1 = comme les prises de référence entre elles) et zones qui ont changé."""
    mu, spread = np.array(profile["shape"]), np.array(profile["shape_spread"])
    d = np.array(take["shape"]) - mu
    s = np.sqrt(spread ** 2 + 1.0)  # plancher de 1 dB : deux prises d'un même moteur ne sont jamais identiques
    z = d / s
    fmu, fsp = np.array(profile["flux"]), np.array(profile["flux_spread"])
    fz = (np.array(take["flux"]) - fmu) / np.sqrt(fsp ** 2 + 0.25)
    irregular = float(np.mean(fz))
    spectral = float(np.sqrt(np.mean(z ** 2)))
    peak = float(z.max())            # un son nouveau tient souvent dans une ou deux bandes (sifflement)
    score = max(spectral, peak / 2, irregular * 0.8)
    zones, hints = [], []
    for key, lo, hi, text, parts in ZONES:
        m = (CENTERS >= lo) & (CENTERS < hi)
        if not m.any():
            continue
        i = int(np.argmax(z[m]))
        zmax, delta = float(z[m][i]), float(d[m][i])   # bande qui a le plus changé dans la zone ; + = plus fort
        zones.append({"zone": key, "delta_db": round(delta, 1), "z": round(zmax, 2)})
        if zmax > 2.5 and delta > 2.0:
            hints.append({"zone": key, "text": text, "parts": parts})
    if irregular > 2.0:
        hints.append({"zone": "regularite", "text": IRREGULAR_HINT[0], "parts": IRREGULAR_HINT[1]})
    verdict = "normal" if score < 2.0 else "a_surveiller" if score < 3.5 else "different"
    if verdict == "normal":
        hints = []
    return {"score": round(score, 2), "verdict": verdict, "zones": zones, "irregularity": round(irregular, 2),
            "hints": hints}
