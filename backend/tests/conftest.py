import os
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp()) / "test.db"
os.environ["DALIL_DATABASE_URL"] = f"sqlite:///{_tmp.as_posix()}"
os.environ["DALIL_ADMIN_PHONES"] = "0550000099"
os.environ["DALIL_DIAGNOSIS_RATE_PER_MINUTE"] = "1000"
os.environ["DALIL_OTP_RATE_PER_MINUTE"] = "1000"
os.environ["DALIL_OTP_PER_PHONE_PER_HOUR"] = "1000"   # les tests se reconnectent souvent avec le même numéro
os.environ["DALIL_LOGIN_RATE_PER_MINUTE"] = "1000"
os.environ["DALIL_FEEDBACK_RATE_PER_MINUTE"] = "1000"   # retours, contacts et demandes de pièce : limite testée à part
os.environ["DALIL_SESSION_COOKIE"] = "false"   # le client de test garde les cookies : cookie testé à part (test_securite.py)
os.environ["DALIL_GLOBAL_RATE_PER_MINUTE"] = "0"   # limite globale par adresse : testée à part (test_securite.py)
# Les tests tournent sur une base à eux : ni les vecteurs ni les modèles de ml/artifacts ne leur correspondent.
os.environ["DALIL_RETRIEVAL_MODE"] = "keyword"
os.environ["DALIL_LLM_PROVIDER"] = "none"
# La recherche réécrit ses fichiers de vecteurs quand des fiches en manquent : jamais ceux de ml/artifacts.
os.environ["DALIL_VECTORS_PATH"] = str(_tmp.parent / "vecteurs")
os.environ["DALIL_WARMUP"] = "false"
os.environ["DALIL_MEDIA_DIR"] = str(_tmp.parent / "media")   # photos des tests, jamais dans data/uploads
os.environ["DALIL_GEOCODER_URL"] = ""   # jamais de requête vers Nominatim pendant les tests
os.environ["DALIL_SOUND_MODEL_PATH"] = str(_tmp.parent / "pas_de_modele_sons")   # modèle des sons : seulement dans son test
# Cache de l'index des mots-clés : dans le dossier temporaire des tests, jamais dans data/processed.
os.environ["DALIL_INDEX_CACHE_DIR"] = str(_tmp.parent / "index_cache")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import models  # noqa: E402,F401
from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.security import ConsoleSms  # noqa: E402
from app.seed import run as seed_run  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _db():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_run(db, demo=True)
    yield


@pytest.fixture()
def db():
    with SessionLocal() as s:
        yield s


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def oran_commune() -> int:
    """Identifiant de la commune d'Oran (code ONS 3101) : l'inscription demande une commune."""
    from sqlalchemy import select
    from app.models import Commune
    with SessionLocal() as s:
        return s.scalar(select(Commune.id).where(Commune.code == "3101"))


def login(client: TestClient, phone: str) -> dict:
    r = client.post("/api/v1/auth/otp/request", json={"phone": phone})
    assert r.status_code == 200, r.text
    norm = r.json()["phone"]
    code = ConsoleSms.last[norm].split()[-1]
    r = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture(scope="session")
def admin_headers(client):
    return login(client, "0550000099")
