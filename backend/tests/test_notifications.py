"""Notifications envoyées par DALIL (fournisseur « console » des tests) : abonnement, essai, envois immédiats
(pièce mise de côté), rappels du jour une seule fois, langue du client."""
from datetime import date, datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models import PartCategory, Product, PushSubscription, Shop, VehicleVariant
from app.notifications import run as daily
from app.services.push import ConsolePush

from .conftest import login

API = "/api/v1"


def _sub(client, h, n):
    body = {"endpoint": f"https://fcm.googleapis.com/fcm/send/abonnement-test-{n}", "keys": {"p256dh": "cle-publique-test", "auth": "secret-test"}}
    assert client.post(f"{API}/me/push", headers=h, json=body).status_code == 201
    return body["endpoint"]


def _uid(client, h):
    return client.get(f"{API}/auth/me", headers=h).json()["id"]


@pytest.fixture(autouse=True)
def _vide():
    ConsolePush.sent.clear()


def test_abonnement_essai_et_desabonnement(client, db):
    assert client.get(f"{API}/push/config").json()["enabled"] is True
    h = login(client, "0698500001")
    assert client.post(f"{API}/me/push/test", headers=h).status_code == 404            # aucun téléphone
    bad = {"endpoint": "http://pas-https.test/x", "keys": {"p256dh": "a", "auth": "b"}}
    assert client.post(f"{API}/me/push", headers=h, json=bad).status_code == 422
    ep = _sub(client, h, 1)
    _sub(client, h, 1)                                                                  # le même téléphone deux fois
    assert db.query(PushSubscription).filter(PushSubscription.endpoint == ep).count() == 1
    assert client.post(f"{API}/me/push/test", headers=h).json() == {"devices": 1}
    assert ConsolePush.sent[-1]["title"] == "DALIL" and ConsolePush.sent[-1]["url"] == "/compte"
    assert client.post(f"{API}/me/push/remove", headers=h, json={"endpoint": ep}).status_code == 204
    assert client.post(f"{API}/me/push/test", headers=h).status_code == 404


def test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client(client, db):
    gerant, acheteur = login(client, "0698500002"), login(client, "0698500003")
    client.patch(f"{API}/auth/me", headers=acheteur, json={"first_name": "Amel", "lang": "ar"})
    _sub(client, gerant, 2)
    _sub(client, acheteur, 3)
    cat = db.scalar(select(PartCategory).where(PartCategory.parent_id.is_not(None)).order_by(PartCategory.id))
    shop = Shop(name="Test Magasin Notif", phone="+213698500099", status="verified", owner_user_id=_uid(client, gerant),
                verified_at=datetime.now(timezone.utc))
    db.add(shop)
    db.flush()
    p = Product(shop_id=shop.id, category_id=cat.id, title="Test pièce notif", price=2000, in_stock=True)
    db.add(p)
    db.commit()

    hold = client.post(f"{API}/holds", headers=acheteur, json={"product_id": p.id, "hours": 4}).json()
    new = [m for m in ConsolePush.sent if m["kind"] == "hold.new"]
    assert len(new) == 1 and new[0]["user_id"] == _uid(client, gerant) and "Amel" in new[0]["body"]
    assert new[0]["url"] == "/espace-magasin"
    client.post(f"{API}/shops/{shop.id}/holds/{hold['id']}", headers=gerant, json={"action": "confirm"})
    done = [m for m in ConsolePush.sent if m["kind"] == "hold.confirmed"]
    assert len(done) == 1 and done[0]["title"] == "القطعة محجوزة لك" and hold["code"] in done[0]["body"]


def test_rappels_du_jour_une_seule_fois(client, db):
    h = login(client, "0698500004")
    vid = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id)).id
    cid = client.post(f"{API}/me/vehicles", headers=h, json={"plate": "43001-115-31", "variant_id": vid, "nickname": "Ma Clio"}).json()["id"]
    soon = (date.today() + timedelta(days=5)).isoformat()
    client.post(f"{API}/me/vehicles/{cid}/papers", headers=h, json={"kind": "assurance", "valid_until": soon})

    # Pas encore abonné : rien
    daily(db)
    # (le rappel de saison, s'il y en a un aujourd'hui, est testé à part : test_occasion_saisons_carnet.py)
    assert not [m for m in ConsolePush.sent if m["user_id"] == _uid(client, h) and m["kind"] != "season.tip"]
    _sub(client, h, 4)
    assert daily(db, dry_run=True)["papers"] >= 1 and not ConsolePush.sent           # essai à blanc : rien d'envoyé
    daily(db)
    mine = [m for m in ConsolePush.sent if m["user_id"] == _uid(client, h) and m["kind"] != "season.tip"]
    assert [m["kind"] for m in mine] == ["papers.soon"]
    assert mine[0]["title"] == "Assurance : plus que 5 jour(s)" and "Ma Clio" in mine[0]["body"]
    assert mine[0]["url"] == f"/compte?papiers={cid}"
    daily(db)                                                                          # rejoué : pas de doublon
    assert len([m for m in ConsolePush.sent if m["user_id"] == _uid(client, h) and m["kind"] != "season.tip"]) == 1
    # Trois jours plus tard, palier « 1 jour » ; puis expiré
    daily(db, today=date.today() + timedelta(days=4))
    daily(db, today=date.today() + timedelta(days=6))
    kinds = [m["kind"] for m in ConsolePush.sent if m["user_id"] == _uid(client, h) and m["kind"] != "season.tip"]
    assert kinds == ["papers.soon", "papers.soon", "papers.expired"]


def test_compte_supprime_plus_de_notifications(client, db):
    h = login(client, "0698500005")
    ep = _sub(client, h, 5)
    assert client.delete(f"{API}/auth/me", headers=h).status_code == 204
    assert db.scalar(select(PushSubscription).where(PushSubscription.endpoint == ep)) is None


def test_demande_de_piece_prevenue_aux_magasins_puis_au_client(client, db):
    from .test_suivi_demandes import _plaquettes, _shops
    (h_shop, sid), = _shops(client, db, 1, "7")
    _sub(client, h_shop, 6)
    me = login(client, "0698500006")
    _sub(client, me, 7)
    req = client.post(f"{API}/part-requests", headers=me, json={"category_id": _plaquettes(db)}).json()
    new = [m for m in ConsolePush.sent if m["kind"] == "request.new" and m["user_id"] == _uid(client, h_shop)]
    assert len(new) == 1 and "Plaquettes de frein avant" in new[0]["body"]
    client.post(f"{API}/part-requests/{req['id']}/responses?shop_id={sid}", headers=h_shop, json={"available": False})
    assert not [m for m in ConsolePush.sent if m["kind"] == "request.answer"]          # « pas en stock » : silence
    client.post(f"{API}/part-requests/{req['id']}/responses?shop_id={sid}", headers=h_shop, json={"available": True, "price": 4300})
    ans = [m for m in ConsolePush.sent if m["kind"] == "request.answer"]
    assert len(ans) == 1 and ans[0]["user_id"] == _uid(client, me) and "4300 DA" in ans[0]["body"] and ans[0]["url"] == "/demandes"


def test_envoi_reel_abonnement_perime_supprime(client, db, monkeypatch):
    """Chemin « webpush » avec un service d'envoi simulé : 201 note l'envoi, 410 retire l'abonnement."""
    import pywebpush

    from app.services import push
    h = login(client, "0698500008")
    ok_ep, gone_ep = _sub(client, h, 8), _sub(client, h, 9)
    calls = []

    class Resp:
        status_code = 410

    def fake(info, data, **kw):
        calls.append((info["endpoint"], kw["vapid_claims"]["sub"]))
        if info["endpoint"] == gone_ep:
            raise pywebpush.WebPushException("parti", response=Resp())

    monkeypatch.setattr(pywebpush, "webpush", fake)
    monkeypatch.setattr(push.get_settings(), "push_subject", "mailto:essai@example.test")
    subs = {s.endpoint: s for s in db.scalars(select(PushSubscription).where(PushSubscription.user_id == _uid(client, h)))}
    push.deliver_now([(s.id, s.endpoint, s.p256dh, s.auth, "{}") for s in subs.values()])
    db.expire_all()
    assert sorted(c[0] for c in calls) == sorted([ok_ep, gone_ep])
    assert db.scalar(select(PushSubscription).where(PushSubscription.endpoint == gone_ep)) is None
    assert db.scalar(select(PushSubscription).where(PushSubscription.endpoint == ok_ep)).last_ok_at is not None
