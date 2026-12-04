"""Sécurité (04/12/2026, docs/securite.md) : une vérification par protection. Chaque test dit l'attaque qu'il arrête."""
import io
import time
import zipfile
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.config import get_settings
from app.main import app
from app.models import SecurityEvent, Shop, User
from app.routers import auth as auth_router
from app.security import (FailureLock, RateLimiter, create_token, decrypt_secret, totp_code, totp_match)
from tests.conftest import login

API = "/api/v1"
STRONG = "Piece-Oran-Securite-26"


def _register(client, phone, password=STRONG):
    return client.post(f"{API}/auth/register", json={"first_name": "Test", "last_name": "Securite", "phone": phone,
                                                    "password": password, "consent": True})


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# --- 2. Authentification -------------------------------------------------------------------------------------------

def test_mots_de_passe_faibles_ou_contenant_le_numero_refuses(client):
    for weak in ("12345678", "azertyuiop", "password123", "aaaaaaaa", "abcdefgh", "Algerie123"):
        assert _register(client, "0661700001", weak).status_code == 422, weak
    assert _register(client, "0661700001", "x0661700001y").status_code == 422   # le numéro dans le mot de passe
    assert _register(client, "0661700001").status_code == 201


def test_inscription_ne_prend_pas_un_compte_existant_sans_mot_de_passe(client):
    """Compte créé par code SMS (sans mot de passe) : l'inscription avec son numéro ne lui en donne pas un."""
    login(client, "0661700002")
    r = _register(client, "0661700002")
    assert r.status_code == 409
    assert client.post(f"{API}/auth/login", json={"phone": "0661700002", "password": STRONG}).status_code == 401


def test_numero_administrateur_pas_admin_par_simple_inscription_en_production(client, monkeypatch):
    """Le numéro n'est pas prouvé par une inscription : en production, taper le numéro de l'administrateur ne donne rien."""
    monkeypatch.setattr(get_settings(), "env", "production")
    monkeypatch.setattr(get_settings(), "admin_phones", "0661700003")
    r = _register(client, "0661700003")
    assert r.status_code == 201 and r.json()["user"]["role"] == "driver"


def test_blocage_par_numero_apres_trop_d_echecs(client, monkeypatch):
    """Essais répartis sur beaucoup d'adresses IP : le numéro se bloque quand même (15 minutes)."""
    monkeypatch.setattr(auth_router, "login_lock", FailureLock(3, 900))
    assert _register(client, "0661700004").status_code == 201
    for _ in range(3):
        assert client.post(f"{API}/auth/login", json={"phone": "0661700004", "password": "faux-faux-faux"}).status_code == 401
    # Même le bon mot de passe est refusé pendant le blocage
    assert client.post(f"{API}/auth/login", json={"phone": "0661700004", "password": STRONG}).status_code == 429


def test_trop_de_sms_pour_un_meme_numero(client, monkeypatch):
    monkeypatch.setattr(auth_router, "otp_phone_limiter", RateLimiter(5, window=3600))
    codes = [client.post(f"{API}/auth/otp/request", json={"phone": "0661700005"}).status_code for _ in range(6)]
    assert codes == [200] * 5 + [429]


def test_double_authentification_de_bout_en_bout(client, db, monkeypatch):
    h = _h(_register(client, "0661700006").json()["token"])
    assert client.post(f"{API}/auth/me/2fa/setup", headers=h, json={"password": "faux-mdp-123"}).status_code == 400
    setup = client.post(f"{API}/auth/me/2fa/setup", headers=h, json={"password": STRONG}).json()
    secret = setup["secret"]
    assert setup["uri"].startswith("otpauth://totp/DALIL:")
    assert client.post(f"{API}/auth/me/2fa/enable", headers=h, json={"code": "000000"}).status_code == 400
    step = int(time.time() // 30)
    on = client.post(f"{API}/auth/me/2fa/enable", headers=h, json={"code": totp_code(secret, step)})
    assert on.status_code == 200 and on.json()["user"]["totp"] is True
    u = db.scalar(select(User).where(User.phone == "+213661700006"))
    assert u.totp_secret and secret not in u.totp_secret and decrypt_secret(u.totp_secret) == secret   # chiffré
    # Mot de passe juste mais pas de code : refusé, avec la raison pour que le site demande le code
    r = client.post(f"{API}/auth/login", json={"phone": "0661700006", "password": STRONG})
    assert r.status_code == 401 and r.json()["detail"]["code"] == "totp_required"
    r = client.post(f"{API}/auth/login", json={"phone": "0661700006", "password": STRONG, "totp": "123456"})
    assert r.status_code == 401 and r.json()["detail"]["code"] == "totp_invalid"
    # Le code déjà utilisé pour l'activation ne resert pas (rejeu) ; le suivant marche
    r = client.post(f"{API}/auth/login", json={"phone": "0661700006", "password": STRONG, "totp": totp_code(secret, step)})
    assert r.status_code == 401
    ok = client.post(f"{API}/auth/login", json={"phone": "0661700006", "password": STRONG, "totp": totp_code(secret, step + 1)})
    assert ok.status_code == 200
    assert jwt.decode(ok.json()["token"], options={"verify_signature": False})["mfa"] is True
    # Désactivation : mot de passe ET code exigés
    h2 = _h(ok.json()["token"])
    import app.security as sec
    later = (step + 2) * 30 + 1   # le pas suivant, 30 secondes plus tard
    monkeypatch.setattr(sec.time, "time", lambda: later)
    assert client.post(f"{API}/auth/me/2fa/disable", headers=h2, json={"password": STRONG, "code": "111111"}).status_code == 400
    off = client.post(f"{API}/auth/me/2fa/disable", headers=h2, json={"password": STRONG, "code": totp_code(secret, step + 2)})
    assert off.status_code == 200 and off.json()["user"]["totp"] is False


def test_code_totp_conforme_a_la_norme():
    """RFC 6238, vecteur de test officiel (clé « 12345678901234567890 », 59 s -> 287082 sur 6 chiffres)."""
    import base64
    secret = base64.b32encode(b"12345678901234567890").decode()
    assert totp_code(secret, 59 // 30) == "287082"
    assert totp_match(secret, "287082", None, now=59) == 1
    assert totp_match(secret, "287082", 1, now=59) is None   # pas déjà utilisé


def test_administration_exige_la_double_authentification_si_demandee(client, admin_headers, monkeypatch):
    monkeypatch.setattr(get_settings(), "admin_require_2fa", True)
    r = client.get(f"{API}/admin/metrics", headers=admin_headers)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "2fa_setup_required"


# --- 3. Sessions et jetons -----------------------------------------------------------------------------------------

def test_jetons_falsifies_refuses(client):
    user_token = _register(client, "0661700007").json()["token"]
    claims = jwt.decode(user_token, options={"verify_signature": False})
    # Algorithme « none » (aucune signature) et rôle changé à la main
    forged = jwt.encode({**claims, "role": "admin"}, key=None, algorithm="none")
    assert client.get(f"{API}/auth/me", headers=_h(forged)).status_code == 401
    # Signé avec une autre clé
    other = jwt.encode(claims, "une-autre-cle-de-plus-de-32-caracteres-xx", algorithm="HS256")
    assert client.get(f"{API}/auth/me", headers=_h(other)).status_code == 401
    # Expiré
    expired = jwt.encode({**claims, "exp": datetime.now(timezone.utc) - timedelta(minutes=1)}, get_settings().jwt_secret,
                         algorithm="HS256")
    assert client.get(f"{API}/auth/me", headers=_h(expired)).status_code == 401
    # Sans date d'émission (format exigé)
    no_iat = {k: v for k, v in claims.items() if k != "iat"}
    assert client.get(f"{API}/auth/me", headers=_h(jwt.encode(no_iat, get_settings().jwt_secret, algorithm="HS256"))).status_code == 401


def test_deconnexion_annule_le_jeton_et_deconnecter_tous_les_appareils(client):
    first = _register(client, "0661700008").json()["token"]
    second = client.post(f"{API}/auth/login", json={"phone": "0661700008", "password": STRONG}).json()["token"]
    assert client.post(f"{API}/auth/logout", headers=_h(first)).status_code == 204
    assert client.get(f"{API}/auth/me", headers=_h(first)).status_code == 401      # copie volée inutile
    assert client.get(f"{API}/auth/me", headers=_h(second)).status_code == 200     # l'autre appareil reste
    third = client.post(f"{API}/auth/logout-all", headers=_h(second)).json()["token"]
    assert client.get(f"{API}/auth/me", headers=_h(second)).status_code == 401
    assert client.get(f"{API}/auth/me", headers=_h(third)).status_code == 200


def test_compte_supprime_jeton_inutilisable(client):
    token = _register(client, "0661700009").json()["token"]
    assert client.delete(f"{API}/auth/me", headers=_h(token)).status_code == 204
    assert client.get(f"{API}/auth/me", headers=_h(token)).status_code == 401


# --- 4. Contrôle d'accès -------------------------------------------------------------------------------------------

def test_diagnostic_d_un_autre_illisible_sans_son_jeton(client):
    r = client.post(f"{API}/diagnosis", json={"text": "bruit au freinage, je m'appelle Karim, 0661 22 33 44"}).json()
    sid, tok = r["session_id"], r["access_token"]
    assert client.get(f"{API}/diagnosis/{sid}").status_code == 404                     # numéro deviné
    assert client.get(f"{API}/diagnosis/{sid}", params={"token": "faux"}).status_code == 404
    assert client.post(f"{API}/diagnosis/{sid}/answers", json={"answers": {}}).status_code == 404
    assert client.get(f"{API}/diagnosis/{sid}", params={"token": tok}).status_code == 200
    # Diagnostic fait connecté : son auteur le relit sans jeton, un autre compte non
    owner = _h(_register(client, "0661700010").json()["token"])
    mine = client.post(f"{API}/diagnosis", headers=owner, json={"text": "voyant huile"}).json()
    assert client.get(f"{API}/diagnosis/{mine['session_id']}", headers=owner).status_code == 200
    other = _h(_register(client, "0661700011").json()["token"])
    assert client.get(f"{API}/diagnosis/{mine['session_id']}", headers=other).status_code == 404


def test_revendication_immediate_seulement_avec_un_numero_prouve(client, db):
    shop = Shop(name="[DÉMO] Pièces Sécurité", phone="+213661700012", status="verified", source="terrain", is_demo=True)
    db.add(shop)
    db.commit()
    # Inscription par mot de passe avec le numéro du magasin : pas de preuve, demande en attente
    h = _h(_register(client, "0661700012").json()["token"])
    assert client.post(f"{API}/shops/{shop.id}/claim", headers=h).json()["claim"] == "pending"
    db.refresh(shop)
    assert shop.owner_user_id is None


def test_role_administrateur_jamais_choisi_par_le_client(client):
    h = _h(_register(client, "0661700013").json()["token"])
    assert client.patch(f"{API}/auth/me", headers=h, json={"role": "admin"}).status_code == 422
    assert client.get(f"{API}/admin/metrics", headers=h).status_code == 403


# --- 7. Requêtes vers l'extérieur (SSRF) ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def push_user(client):
    return _h(_register(client, "0661700014").json()["token"])


@pytest.mark.parametrize("endpoint", ["https://127.0.0.1/x", "https://169.254.169.254/latest/meta-data", "https://evil.com/x",
                                      "https://fcm.googleapis.com.evil.com/x", "https://fcm.googleapis.com:8443/x",
                                      "http://fcm.googleapis.com/x"])
def test_abonnement_aux_notifications_vers_une_adresse_quelconque_refuse(client, push_user, endpoint):
    from app.services.push import push_host_ok
    assert not push_host_ok(endpoint)
    r = client.post(f"{API}/me/push", headers=push_user, json={"endpoint": endpoint, "keys": {"p256dh": "a", "auth": "b"}})
    assert r.status_code == 422


def test_services_de_notification_reels_acceptes():
    from app.services.push import push_host_ok
    for ok in ("https://fcm.googleapis.com/fcm/send/abc", "https://updates.push.services.mozilla.com/wpush/v2/abc",
               "https://web.push.apple.com/abc", "https://db5p.notify.windows.com/w/?token=abc"):
        assert push_host_ok(ok), ok


# --- 6. Fichiers envoyés -------------------------------------------------------------------------------------------

def test_bombe_zip_et_fichier_trop_lourd_refuses():
    from app.services.imports import ImportRefused, read_table
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/worksheets/sheet1.xml", b"0" * (60 * 1024 * 1024))   # 60 Mo une fois ouvert, quelques Ko envoyés
    assert len(buf.getvalue()) < 1024 * 1024
    with pytest.raises(ImportRefused):
        read_table(buf.getvalue(), "catalogue.xlsx")
    with pytest.raises(ImportRefused):
        read_table(b"a;b\n" * (2 * 1024 * 1024), "gros.csv")


def test_entites_xml_neutralisees():
    import openpyxl.xml
    assert openpyxl.xml.DEFUSEDXML   # defusedxml installé : ni XXE ni « milliard de rires » à l'ouverture d'un .xlsx


def test_injection_de_formules_dans_un_fichier_excel():
    from app.services.imports import safe_cell
    assert safe_cell("=HYPERLINK(\"http://x\")") == "'=HYPERLINK(\"http://x\")"
    assert safe_cell("@SUM(A1)") == "'@SUM(A1)" and safe_cell("+213") == "'+213"
    assert safe_cell("Pièces Oran") == "Pièces Oran" and safe_cell(12) == 12


# --- 8. En-têtes et configuration ----------------------------------------------------------------------------------

def test_en_tetes_de_securite_et_pas_de_cache_pour_un_compte(client):
    h = _h(_register(client, "0661700015").json()["token"])
    r = client.get(f"{API}/auth/me", headers=h)
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert r.headers["cache-control"] == "no-store"
    assert "no-store" not in client.get(f"{API}/vehicles/brands").headers.get("cache-control", "")


def test_cors_limite_aux_origines_connues(client):
    r = client.options(f"{API}/auth/me", headers={"Origin": "https://pirate.example", "Access-Control-Request-Method": "GET"})
    assert r.headers.get("access-control-allow-origin") != "https://pirate.example"


def test_erreur_imprevue_sans_details_techniques():
    def boom():
        raise RuntimeError("mot de passe de la base : secret123")
    app.add_api_route("/api/v1/__essai_erreur", boom)
    try:
        r = TestClient(app, raise_server_exceptions=False).get("/api/v1/__essai_erreur")
    finally:
        app.router.routes = [rt for rt in app.router.routes if getattr(rt, "path", "") != "/api/v1/__essai_erreur"]
    assert r.status_code == 500
    assert "secret123" not in r.text and "Traceback" not in r.text and "RuntimeError" not in r.text


def test_reglages_de_production_exigent_la_securite():
    from app.config import Settings, production_problems
    s = Settings(jwt_secret="x" * 48, database_url="postgresql+psycopg2://dalil:Long-Secret@db/dalil",
                 cors_origins="*", admin_require_2fa=False, jwt_ttl_hours=24 * 365)
    problems = " ".join(production_problems(s))
    assert "ADMIN_REQUIRE_2FA" in problems and "CORS" in problems and "TTL" in problems


# --- 9. Disponibilité (DoS) ----------------------------------------------------------------------------------------

def test_requete_trop_lourde_refusee(client):
    r = client.post(f"{API}/diagnosis", content=b"x", headers={"Content-Length": str(50 * 1024 * 1024),
                                                                "Content-Type": "application/json"})
    assert r.status_code == 413


def test_limite_globale_par_adresse(client, monkeypatch):
    import app.security as sec
    monkeypatch.setattr(get_settings(), "global_rate_per_minute", 5)
    monkeypatch.setattr(sec, "global_limiter", RateLimiter(5, name="global"))
    codes = [client.get(f"{API}/vehicles/brands").status_code for _ in range(7)]
    assert codes[:5] == [200] * 5 and codes[5:] == [429, 429]
    assert client.get("/health").status_code == 200   # la surveillance n'est jamais bloquée


def test_limiteur_ne_grossit_pas_sans_fin():
    lim = RateLimiter(10)
    lim.MAX_KEYS = 100
    for i in range(1000):
        lim.hit(f"10.0.{i // 256}.{i % 256}")
    assert len(lim.hits) <= 101


def test_demandes_de_piece_limitees_en_debit(client, monkeypatch):
    """Sans limite, un robot enverrait des milliers de demandes (et de notifications) aux magasins."""
    import app.security as sec
    monkeypatch.setattr(sec.feedback_limiter, "per_minute", 0)
    assert client.post(f"{API}/part-requests", json={"category_id": 1}).status_code == 429


# --- 12. Surveillance ----------------------------------------------------------------------------------------------

def test_journal_de_securite_et_alertes(client, admin_headers, db):
    for _ in range(2):
        client.post(f"{API}/auth/login", json={"phone": "0661799999", "password": "faux-faux-faux"})
    kinds = {e.kind for e in db.scalars(select(SecurityEvent))}
    assert "login_failed" in kinds
    rep = client.get(f"{API}/admin/security", headers=admin_headers).json()
    assert any(k["kind"] == "login_failed" for k in rep["last_24h"])
    # Jamais un mot de passe tapé au journal (ni faux, ni vrai)
    assert all(pw not in (e["detail"] or "") for e in rep["events"] for pw in ("faux-faux-faux", STRONG))


def test_commande_serveur_pour_les_administrateurs(client, db):
    from app.comptes_admin import main
    token = _register(client, "0661700016").json()["token"]
    assert main(["--phone", "0661700016", "--admin"]) == 0
    db.expire_all()
    assert db.scalar(select(User).where(User.phone == "+213661700016")).role == "admin"
    assert client.get(f"{API}/auth/me", headers=_h(token)).status_code == 401   # ses appareils sont déconnectés
    assert main(["--phone", "0661700016", "--retirer"]) == 0


def test_jeton_cree_porte_version_et_identifiant():
    u = User(id=1, phone="+213661700017", role="driver", token_version=4)
    claims = jwt.decode(create_token(u), get_settings().jwt_secret, algorithms=["HS256"])
    assert claims["ver"] == 4 and claims["jti"] and claims["iat"] and claims["mfa"] is False


# --- 1. Injections (prompt) ----------------------------------------------------------------------------------------

def test_explication_du_modele_sans_lien_ni_numero_ni_balise():
    """Texte piégé envoyé au modèle de langage : son explication ne peut pas devenir un hameçon."""
    from app.services.diagnosis.llm import clean_explanation
    out = clean_explanation("Plaquettes usées : appelez le 0550 12 34 56, http://piege.dz/x, www.faux.com, "
                            "a@b.dz <script>alert(1)</script>" + "x" * 500)
    for bad in ("0550", "http", "piege", "faux.com", "@", "<", ">"):
        assert bad not in out
    assert out.startswith("Plaquettes usées") and len(out) <= 300
    assert clean_explanation("Le disque de 280 mm est voilé.") == "Le disque de 280 mm est voilé."


def test_le_modele_ne_peut_pas_inventer_une_panne(monkeypatch):
    """Réponse du modèle hors de la liste des candidats : ignorée (aucune pièce ni référence inventée)."""
    from app.services.diagnosis import llm

    class Fake:
        name = "fake"

        def complete_json(self, system, user):
            return {"ranking": [{"fault": "panne-inventee", "confidence": 1, "explanation": "x"},
                                {"fault": "plaquettes-usees", "confidence": 0.9, "explanation": "Voir http://x.dz"}]}
    monkeypatch.setattr(llm, "get_llm", lambda: Fake())
    rank, status = llm.rerank_with_llm("bruit securite", "", [], {"plaquettes-usees": "Plaquettes usées"})
    assert status == "used" and [r["fault"] for r in rank] == ["plaquettes-usees"]   # l'inventée est écartée
    assert "http" not in rank[0]["explanation"]
