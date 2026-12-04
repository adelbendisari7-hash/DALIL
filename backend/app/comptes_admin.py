"""Administrateurs, depuis le serveur (production : une inscription par mot de passe ne prouve pas le numéro, donc ne
donne jamais le rôle d'administrateur ; avoir la main sur le serveur, si).

    python -m app.comptes_admin --liste
    python -m app.comptes_admin --phone 0550123456 --admin          # le compte (déjà inscrit) devient administrateur
    python -m app.comptes_admin --phone 0550123456 --retirer        # redevient automobiliste
    python -m app.comptes_admin --phone 0550123456 --reset-2fa      # téléphone d'authentification perdu
    python -m app.comptes_admin --phone 0550123456 --deconnecter    # tous ses appareils déconnectés

Chaque opération déconnecte les appareils du compte et s'écrit dans le journal de sécurité (Admin > Sécurité).
"""
from __future__ import annotations

import argparse

from sqlalchemy import select

from .db import SessionLocal
from .models import User
from .security import normalize_phone, security_event


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Administrateurs de DALIL")
    p.add_argument("--phone")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--liste", action="store_true")
    g.add_argument("--admin", action="store_true")
    g.add_argument("--retirer", action="store_true")
    g.add_argument("--reset-2fa", action="store_true")
    g.add_argument("--deconnecter", action="store_true")
    a = p.parse_args(argv)
    with SessionLocal() as db:
        if a.liste:
            for u in db.scalars(select(User).where(User.role == "admin").order_by(User.id)):
                print(f"{u.phone}  {u.name or ''}  double authentification : {'oui' if u.totp_enabled_at else 'NON'}")
            return 0
        if not a.phone:
            p.error("--phone est exigé")
        user = db.scalar(select(User).where(User.phone == normalize_phone(a.phone)))
        if user is None:
            print("Aucun compte avec ce numéro : la personne s'inscrit d'abord sur DALIL.")
            return 1
        if a.admin:
            user.role, kind = "admin", "role_admin_granted"
        elif a.retirer:
            user.role, kind = "driver", "role_changed"
        elif a.reset_2fa:
            user.totp_secret = user.totp_enabled_at = user.totp_last_step = user.totp_backup_codes = None
            kind = "totp_disabled"
        else:
            kind = "logout_all"
        user.token_version = (user.token_version or 0) + 1
        security_event(kind, None, user.id, "commande serveur (app.comptes_admin)", db=db)
        db.commit()
        print(f"Fait : {user.phone} ({kind}). Ses appareils sont déconnectés.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
