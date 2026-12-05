"""Génère, à partir des modèles SQLAlchemy du backend, les pièces du mémoire qui décrivent la base :

- `sources/schema.json` : tables, colonnes, types, clés (lu par `diagrammes.mjs` pour dessiner le MPD) ;
- `06-MPD-schema-postgresql.sql` : script SQL complet pour PostgreSQL (PostGIS et pgvector compris) ;
- `05-MLD-modele-logique.md` : modèle logique des données, table par table.

Rejouable : `cd backend && .venv/Scripts/python ../docs/memoire/sources/generer_mld_mpd.py`
La base décrite est toujours celle du code (`backend/app/models.py`) : relancer après chaque migration.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
MEMOIRE = ICI.parent
RACINE = MEMOIRE.parents[1]
sys.path.insert(0, str(RACINE / "backend"))

from sqlalchemy.dialects import postgresql  # noqa: E402
from sqlalchemy.schema import CreateIndex, CreateTable  # noqa: E402

import app.models  # noqa: E402,F401
from app.db import Base  # noqa: E402

PG = postgresql.dialect()

# Domaine et rôle de chaque table (ordre d'affichage du MLD et du MPD)
GROUPES: list[tuple[str, list[tuple[str, str]]]] = [
    ("Géographie", [
        ("wilayas", "Les 69 wilayas (découpage de 2026), avec le centre et le cadre de la carte"),
        ("communes", "Communes de chaque wilaya"),
    ]),
    ("Comptes, sécurité et notifications", [
        ("users", "Comptes : automobiliste, mécanicien, gérant de magasin, administrateur"),
        ("otp_codes", "Codes à usage unique envoyés par SMS (empreinte seulement)"),
        ("revoked_tokens", "Jetons de connexion annulés avant leur expiration"),
        ("security_events", "Journal de sécurité (échecs de connexion, blocages, changements de rôle)"),
        ("admin_actions", "Journal des actions des administrateurs"),
        ("push_subscriptions", "Téléphones qui acceptent les notifications"),
        ("notifications_sent", "Rappels déjà envoyés (chacun une seule fois)"),
        ("media_blobs", "Photos rangées dans la base (JPEG nettoyé)"),
    ]),
    ("Référentiel des véhicules", [
        ("brands", "Marques"),
        ("models", "Modèles d'une marque"),
        ("vehicle_variants", "Versions d'un modèle : années, motorisation, carburant"),
    ]),
    ("Voitures du client", [
        ("user_vehicles", "Voiture d'un client, matricule unique dans toute la base"),
        ("plate_reports", "Signalement d'un matricule déjà enregistré par un autre compte"),
        ("vehicle_transfers", "Carnet transmis à l'acheteur lors d'une revente"),
        ("maintenance_visits", "Passage au garage noté dans le carnet d'entretien"),
        ("maintenance_records", "Opération d'entretien (vidange, courroie...)"),
        ("vehicle_documents", "Contrôle technique et assurance, avec leur date de fin"),
        ("fuel_fills", "Pleins de carburant (calcul de la consommation)"),
        ("vehicle_sound_profiles", "Empreinte sonore du moteur en bon état"),
        ("vehicle_sound_checks", "Contrôle d'un nouvel enregistrement contre l'empreinte"),
        ("price_watches", "Pièces dont le client suit le prix"),
    ]),
    ("Pièces et connaissances de diagnostic", [
        ("part_categories", "Taxonomie des pièces (familles et sous-familles, synonymes)"),
        ("part_references", "Références exactes des pièces (lues, jamais générées)"),
        ("faults", "Pannes types"),
        ("fault_parts", "Lien panne -> pièces, avec un poids"),
        ("dtc_codes", "Codes défaut OBD-II expliqués en français"),
        ("dtc_parts", "Lien code OBD -> pièces, avec un poids"),
        ("knowledge_chunks", "Base de connaissances de la recherche (texte, vecteur, licence)"),
    ]),
    ("Magasins et catalogue", [
        ("shops", "Magasins de pièces, casses, pneus et garages"),
        ("shop_claims", "Revendication d'une fiche créée par l'équipe"),
        ("shop_members", "Employés d'un magasin et leurs accès"),
        ("shop_activity", "Journal du magasin, lu par le gérant"),
        ("shop_brands", "Marques vendues par un magasin"),
        ("shop_categories", "Familles de pièces vendues par un magasin"),
        ("products", "Catalogue : produits d'un magasin"),
        ("product_fitments", "Compatibilité produit -> version de véhicule"),
        ("price_points", "Historique des prix"),
        ("part_holds", "Pièce mise de côté pour un client"),
        ("shop_ratings", "Notes en étoiles et avis"),
        ("shop_events", "Statistiques : apparitions et fiches ouvertes"),
        ("search_events", "Pièces cherchées près d'un lieu (sans donnée personnelle)"),
    ]),
    ("Diagnostic, demandes et retours", [
        ("diagnosis_sessions", "Trace de chaque diagnostic (texte, résultat, version du modèle)"),
        ("part_requests", "Demande de pièce diffusée aux magasins"),
        ("request_responses", "Réponse d'un magasin à une demande"),
        ("contact_events", "Appel, WhatsApp ou itinéraire vers un magasin"),
        ("feedback", "Retours : pièce trouvée, diagnostic juste"),
        ("vehicle_requests", "Véhicules absents du référentiel, demandés par les utilisateurs"),
        ("mechanic_jobs", "Voiture d'un client chez un mécanicien"),
        ("second_opinions", "Deuxième avis d'un mécanicien sur un diagnostic"),
    ]),
]


def type_sql(col) -> str:
    try:
        return col.type.compile(dialect=PG)
    except Exception:  # pragma: no cover - type sans équivalent
        return str(col.type)


def tables_ordonnees():
    md = Base.metadata
    vus = set()
    for groupe, tables in GROUPES:
        for nom, desc in tables:
            vus.add(nom)
            yield groupe, md.tables[nom], desc
    reste = sorted(set(md.tables) - vus)
    if reste:
        raise SystemExit(f"Tables sans domaine dans GROUPES : {reste}")


def construire_schema() -> list[dict]:
    """Schéma actuel du code, sous la forme de schema.json (comparé au fichier par tests/test_memoire_a_jour.py)."""
    classes = {m.local_table.name: m.class_.__name__ for m in Base.registry.mappers}
    out = []
    for groupe, t, desc in tables_ordonnees():
        cols = []
        for c in t.columns:
            fk = next(iter(c.foreign_keys), None)
            cols.append({
                "name": c.name,
                "type": type_sql(c),
                "pk": c.primary_key,
                "nullable": bool(c.nullable) and not c.primary_key,
                "unique": bool(c.unique),
                "fk": None if fk is None else {
                    "table": fk.column.table.name, "column": fk.column.name, "ondelete": fk.ondelete,
                },
            })
        uniques = [[c.name for c in u.columns] for u in t.constraints
                   if u.__class__.__name__ == "UniqueConstraint" and len(u.columns) > 1]
        out.append({"name": t.name, "class": classes[t.name], "group": groupe, "desc": desc, "columns": cols,
                    "unique": uniques})
    return out


def exporter_schema() -> list[dict]:
    out = construire_schema()
    (ICI / "schema.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def ecrire_mpd_sql() -> None:
    md = Base.metadata
    lignes = [
        "-- DALIL : modèle physique des données (MPD), PostgreSQL 16 + PostGIS + pgvector",
        "-- Généré depuis backend/app/models.py par docs/memoire/sources/generer_mld_mpd.py : ne pas modifier à la main.",
        "-- En service, la base est créée par les migrations Alembic (backend/alembic/versions, 0001 à 0031) ;",
        "-- ce script en donne l'état final, table par table, dans l'ordre des dépendances.",
        "",
        "CREATE EXTENSION IF NOT EXISTS postgis;",
        "CREATE EXTENSION IF NOT EXISTS vector;",
        "",
    ]
    domaine = {nom: g for g, tables in GROUPES for nom, _ in tables}
    for t in md.sorted_tables:
        lignes.append(f"-- {domaine[t.name]} : {t.name}")
        lignes.append(str(CreateTable(t).compile(dialect=PG)).strip() + ";")
        for idx in sorted(t.indexes, key=lambda i: i.name or ""):
            lignes.append(str(CreateIndex(idx).compile(dialect=PG)).strip() + ";")
        lignes.append("")
    lignes += [
        "-- Position des magasins : colonne PostGIS calculée depuis lat/lng, indexée pour les recherches de proximité",
        "ALTER TABLE shops ADD COLUMN geom geography(Point, 4326) GENERATED ALWAYS AS (",
        "  CASE WHEN lat IS NULL OR lng IS NULL THEN NULL",
        "  ELSE ST_SetSRID(ST_MakePoint(lng, lat), 4326)::geography END) STORED;",
        "CREATE INDEX ix_shops_geom ON shops USING GIST (geom);",
        "",
    ]
    (MEMOIRE / "06-MPD-schema-postgresql.sql").write_text("\n".join(lignes), encoding="utf-8")


def ecrire_mld(schema: list[dict]) -> None:
    nb_fk = sum(1 for t in schema for c in t["columns"] if c["fk"])
    L = [
        "# DALIL : modèle logique des données (MLD)",
        "",
        "Le MLD traduit le MCD (`04-MCD-modele-conceptuel.md`) en relations. Il est écrit avec les noms réels des "
        "tables et des colonnes de la base, pour qu'on retrouve chaque relation dans le code "
        "(`backend/app/models.py`) et dans le script du MPD (`06-MPD-schema-postgresql.sql`).",
        "",
        f"**{len(schema)} relations**, **{nb_fk} clés étrangères**. Généré par "
        "`docs/memoire/sources/generer_mld_mpd.py` à partir du code : à relancer après chaque migration.",
        "",
        "## Notation",
        "",
        "- `RELATION (`<ins>clé primaire</ins>`, attribut, #clé_étrangère)` : la clé primaire est soulignée, une clé "
        "étrangère est précédée de `#`. Une clé primaire composée de clés étrangères (table d'association) porte les deux marques.",
        "- Sous chaque relation : la table référencée par chaque clé étrangère, et les contraintes d'unicité.",
        "",
        "## Règles de passage du MCD au MLD appliquées",
        "",
        "1. Chaque entité devient une relation ; son identifiant devient la clé primaire (`id` entier auto-incrémenté, "
        "sauf `wilayas.code`, `dtc_codes.code`, `media_blobs.name` et `revoked_tokens.jti`).",
        "2. Une association de cardinalités (x,1)-(x,n) disparaît : la relation du côté (x,1) reçoit une clé étrangère "
        "vers l'autre (ex. `products.shop_id`). Une cardinalité minimale 0 donne une clé étrangère qui peut être vide.",
        "3. Une association (x,n)-(x,n) devient une relation dont la clé primaire réunit les deux clés étrangères, et qui "
        "garde les attributs portés par l'association (ex. `shop_categories`, `fault_parts`, `request_responses`).",
        "4. Une association réflexive (famille de pièces -> famille parente) donne une clé étrangère vers la même relation "
        "(`part_categories.parent_id`).",
        "",
        "## Correspondance MCD -> MLD",
        "",
        "| Entité ou association du MCD | Relation du MLD |",
        "| --- | --- |",
    ]
    for ent, rel in CORRESPONDANCE:
        L.append(f"| {ent} | `{rel}` |")
    L.append("")
    for groupe, tables in GROUPES:
        L.append(f"## {groupe}")
        L.append("")
        for nom, desc in tables:
            t = next(x for x in schema if x["name"] == nom)
            morceaux = []
            for c in t["columns"]:
                n = c["name"]
                if c["fk"]:
                    n = "#" + n
                if c["pk"]:
                    n = f"<ins>{n}</ins>"
                morceaux.append(n)
            L.append(f"**{nom}** ({', '.join(morceaux)})")
            L.append("")
            details = [f"*{desc}.*"]
            for c in t["columns"]:
                if c["fk"]:
                    od = f", suppression : {c['fk']['ondelete']}" if c["fk"]["ondelete"] else ""
                    vide = "" if c["nullable"] else ", obligatoire"
                    details.append(f"`{c['name']}` -> `{c['fk']['table']}.{c['fk']['column']}`{vide}{od}")
            for c in t["columns"]:
                if c["unique"] and not c["pk"]:
                    details.append(f"`{c['name']}` unique")
            for u in t["unique"]:
                details.append(f"({', '.join(u)}) unique")
            L.append("- " + "\n- ".join(details))
            L.append("")
    (MEMOIRE / "05-MLD-modele-logique.md").write_text("\n".join(L), encoding="utf-8")


CORRESPONDANCE = [
    ("WILAYA, COMMUNE ; association « appartenir »", "wilayas, communes (communes.wilaya_code)"),
    ("UTILISATEUR ; « habiter »", "users (users.commune_id)"),
    ("MARQUE, MODÈLE, VERSION ; « appartenir à », « se décliner en »", "brands, models, vehicle_variants"),
    ("VOITURE ; « posséder », « être de la version »", "user_vehicles (user_id, variant_id)"),
    ("PASSAGE AU GARAGE, OPÉRATION D'ENTRETIEN, PAPIER, PLEIN ; « noter », « regrouper », « concerner », « acheter chez », « avoir », « faire le plein »", "maintenance_visits, maintenance_records, vehicle_documents, fuel_fills"),
    ("EMPREINTE SONORE, CONTRÔLE SONORE", "vehicle_sound_profiles, vehicle_sound_checks"),
    ("TRANSFERT DE CARNET ; « transmettre », « céder », « accepter »", "vehicle_transfers (from_user_id, accepted_by)"),
    ("FAMILLE DE PIÈCE ; « être sous-famille de » (réflexive)", "part_categories (parent_id)"),
    ("RÉFÉRENCE DE PIÈCE ; « désigner », « convenir à »", "part_references (category_id, variant_id)"),
    ("PANNE TYPE ; association « mettre en cause » (poids)", "faults ; fault_parts"),
    ("CODE OBD ; association « incriminer » (poids)", "dtc_codes ; dtc_parts"),
    ("MAGASIN ; « gérer », « se situer dans »", "shops (owner_user_id, commune_id)"),
    ("association « vendre la marque » ; « vendre la famille »", "shop_brands ; shop_categories"),
    ("association « travailler pour » (accès, statut)", "shop_members"),
    ("association « revendiquer » (statut, motif)", "shop_claims"),
    ("PRODUIT ; « proposer », « être de la famille » ; association « être compatible avec »",
     "products (shop_id, category_id) ; product_fitments"),
    ("MISE DE CÔTÉ ; « demander », « recevoir », « concerner »", "part_holds (user_id, shop_id, product_id)"),
    ("association « noter » (étoiles, accueil, commentaire, réponse...)", "shop_ratings (shop_id, user_id), unique par couple"),
    ("DIAGNOSTIC ; « lancer », « concerner », « porter sur »",
     "diagnosis_sessions (user_id, user_vehicle_id, mechanic_job_id ; variant_id, non dessiné)"),
    ("DEMANDE DE PIÈCE ; « émettre », « être issue de », « porter sur » ; association « répondre »",
     "part_requests ; request_responses"),
    ("DOSSIER MÉCANICIEN ; « suivre »", "mechanic_jobs (mechanic_user_id)"),
    ("DEUXIÈME AVIS ; « porter sur » (le diagnostic), « donner » (le mécanicien)",
     "second_opinions (session_id unique, mechanic_user_id ; user_id, wilaya_code, fault_id, category_id, non dessinés : "
     "l'auteur est celui qui a lancé le diagnostic, la wilaya est la sienne)"),
    ("association « suivre le prix » (prix de référence)", "price_watches (user_id, category_id ; variant_id facultatif)"),
    ("SIGNALEMENT DE MATRICULE ; « signaler »", "plate_reports (reporter_user_id)"),
    ("Données hors MCD : base de connaissances, historique et traces d'usage",
     "knowledge_chunks, price_points, contact_events, feedback, shop_events, search_events, shop_activity, "
     "vehicle_requests"),
    ("Données techniques (sécurité, notifications, photos)", "otp_codes, revoked_tokens, security_events, admin_actions, "
                                                             "push_subscriptions, notifications_sent, media_blobs"),
]


if __name__ == "__main__":
    schema = exporter_schema()
    ecrire_mpd_sql()
    ecrire_mld(schema)
    print(f"{len(schema)} tables : schema.json, 05-MLD-modele-logique.md, 06-MPD-schema-postgresql.sql")
