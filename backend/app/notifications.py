"""Rappels du jour envoyés sur les téléphones abonnés (une fois par jour, vers 9 h) :

    python -m app.notifications            # envoie
    python -m app.notifications --dry-run  # compte sans rien envoyer ni noter

- papiers (contrôle technique, assurance) : à 30, 7 et 1 jours de la fin, puis expirés (chaque palier une fois) ;
- entretien à faire : une fois par mois tant qu'il reste à faire ;
- prix suivis : une fois par nouveau prix plus bas ;
- saison (vents de sable, chaleurs, pluies, froid) : une fois par an, aux clients qui ont une voiture.
Rejouable : un rappel déjà envoyé n'est jamais renvoyé (table notifications_sent).
"""
from __future__ import annotations

import argparse
import logging
import threading
import time
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from .clock import today_algiers
from .models import PushSubscription, User, UserVehicle
from .security import purge_security_data
from .services import maintenance, price_watch, push, seasons, vehicle_papers

log = logging.getLogger("dalil.notifications")
DOCS = {"controle": "Contrôle technique", "assurance": "Assurance"}


def _bucket(days_left: int) -> str:
    return "expire" if days_left < 0 else "j1" if days_left <= 1 else "j7" if days_left <= 7 else "j30"


def run(db: Session, today: date | None = None, dry_run: bool = False) -> dict:
    from .routers.account import vehicle_label
    today = today or today_algiers()
    counts = {"papers": 0, "maintenance": 0, "prices": 0, "season": 0}
    user_ids = sorted(set(db.scalars(select(PushSubscription.user_id))))
    season = seasons.current(today)

    def send(uid: int, key: str, kind: str, url: str, **values) -> None:
        if dry_run:
            sent = not db.scalar(select(push.NotificationSent.id).where(push.NotificationSent.user_id == uid,
                                                                       push.NotificationSent.key == key))
        else:
            sent = push.once(db, uid, key)
            if sent:
                push.notify(db, [uid], kind, url, wait=True, **values)
        if sent:
            counts[kind.split(".")[0] if kind != "maintenance.due" else "maintenance"] += 1

    for uid in user_ids:
        user = db.get(User, uid)
        has_car = db.scalar(select(UserVehicle.id).where(UserVehicle.user_id == uid).limit(1)) is not None
        if season and has_car:
            send(uid, f"saison:{season['id']}:{today.year}", "season.tip", "/compte", title=season["title"],
                 body=season["body"])
        for car in db.scalars(select(UserVehicle).where(UserVehicle.user_id == uid)):
            name = car.nickname or vehicle_label(car)
            for p in vehicle_papers.alerts(db, car, today):
                b = _bucket(p["days_left"])
                when = date.fromisoformat(p["valid_until"]).strftime("%d/%m/%Y")
                send(uid, f"papiers:{p['id']}:{b}", "papers.expired" if b == "expire" else "papers.soon",
                     f"/compte?papiers={car.id}", doc=DOCS.get(p["kind"], p["kind"]), n=max(p["days_left"], 0),
                     car=name, date=when)
            due = [i for i in maintenance.due_items(db, car) if i["status"] == "due"]
            if due:
                items = sorted(i["item"] for i in due)
                send(uid, f"entretien:{car.id}:{'+'.join(items)}:{today:%Y-%m}", "maintenance.due",
                     f"/compte?entretien={car.id}", car=name, items=", ".join(i["name"].lower() for i in due))
        for w in price_watch.watches(db, user):
            if w["alert"] == "drop" and w["lowest"]:
                low = w["lowest"]
                send(uid, f"prix:{w['id']}:{low['price']:g}", "price.drop", "/compte", part=w["part"] or "",
                     price=f"{low['price']:,.0f}".replace(",", " "), shop=low["shop"]["name"])
    if not dry_run:
        db.commit()
    return counts


def start_daily_loop(hour: int) -> None:
    """Dans l'API, quand aucun planificateur n'est disponible : un fil qui lance les rappels chaque jour à `hour` h
    (heure d'Alger). Activé par DALIL_PUSH_DAILY_HOUR (0 à 23)."""
    from .db import SessionLocal
    from .services.shop_onboarding import ALGIERS

    def loop() -> None:
        while True:
            now = datetime.now(ALGIERS)
            nxt = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if nxt <= now:
                nxt += timedelta(days=1)
            time.sleep((nxt - now).total_seconds())
            try:
                with SessionLocal() as db:
                    log.info("Rappels du jour : %s", run(db))
                    log.info("Journal de sécurité nettoyé : %s", purge_security_data(db))
            except Exception:
                log.exception("Rappels du jour interrompus")

    threading.Thread(target=loop, daemon=True, name="dalil-rappels").start()


def main() -> None:
    from .db import SessionLocal
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="compter sans envoyer ni noter")
    args = ap.parse_args()
    with SessionLocal() as db:
        print(run(db, dry_run=args.dry_run))
        if not args.dry_run:   # conservation limitée du journal de sécurité (6 mois) et des jetons révoqués
            print(purge_security_data(db))


if __name__ == "__main__":
    main()
