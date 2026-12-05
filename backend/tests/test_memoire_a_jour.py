"""Le dossier du mémoire (docs/memoire) suit l'application : si le modèle de données change sans que les
diagrammes de classes, le MLD et le MPD soient régénérés, ce test échoue.

Pour le réparer : `cd backend && .venv/Scripts/python ../docs/memoire/sources/generer_mld_mpd.py`, puis
`node docs/memoire/sources/diagrammes.mjs` et `python docs/memoire/sources/generer_word.py` ; mettre aussi à jour
le MCD, la correspondance MCD -> MLD et le cahier allégé si une entité ou une association a changé.
"""
import importlib.util
import json
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[2] / "docs" / "memoire" / "sources"


def _generateur():
    spec = importlib.util.spec_from_file_location("generer_mld_mpd", SOURCES / "generer_mld_mpd.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_schema_du_memoire_a_jour():
    actuel = _generateur().construire_schema()
    enregistre = json.loads((SOURCES / "schema.json").read_text(encoding="utf-8"))
    assert actuel == enregistre, (
        "Le modèle de données a changé : régénérer le dossier du mémoire (voir docs/memoire/README.md, « Régénérer »)"
    )


def test_images_du_memoire_presentes():
    images = SOURCES.parent / "images"
    for prefixe in ("uc-", "classes-", "mcd-", "mpd-", "mot-"):
        assert list(images.glob(f"{prefixe}*.png")), f"diagrammes {prefixe} manquants dans docs/memoire/images"
