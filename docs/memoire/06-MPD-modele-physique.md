# DALIL : modèle physique des données (MPD)

Le MPD est la base telle qu'elle existe : **PostgreSQL 16** avec **PostGIS** (positions) et **pgvector** (vecteurs de recherche). Il est généré à partir du code (`backend/app/models.py`) ; en service, la base est créée par 31 migrations Alembic (`backend/alembic/versions/`).

- **Script SQL complet** : `06-MPD-schema-postgresql.sql` (tables dans l'ordre des dépendances, index, colonne PostGIS).
- **Diagrammes** ci-dessous, un par domaine (images PNG et SVG dans `images/`).

**Notation.** `PK` clé primaire (soulignée), `FK` clé étrangère, `U` valeur unique, `NN` NOT NULL. Pattes de corbeau : côté table fille, « zéro ou plusieurs » ; côté table mère, deux traits (« exactement un ») si la clé est obligatoire, un cercle et un trait (« zéro ou un ») si elle peut être vide. Table grisée : table d'un autre domaine, montrée par sa clé.

## Choix physiques

| Choix | Raison |
| --- | --- |
| `shops.geom geography(Point, 4326)` calculée depuis `lat`/`lng`, index GIST | Recherches de proximité rapides ; le même code tourne aussi sur SQLite (tests) avec `lat`/`lng` seuls |
| `knowledge_chunks.embedding VECTOR(1024)` (pgvector) | Recherche par vecteurs (Qwen3-Embedding) dans la même base que le métier ; JSON sur SQLite |
| Listes et objets en `JSON` (synonymes, horaires, accès d'un employé, résultat d'un diagnostic) | Données lues d'un bloc, sans requête sur leur contenu |
| `TIMESTAMPTZ` partout | Heures enregistrées en UTC, affichées à l'heure d'Alger |
| `ON DELETE CASCADE` sur les données d'une voiture, d'un magasin ou d'un compte | La suppression d'un compte efface ses données (loi 18-07) |
| `ON DELETE SET NULL` sur les traces (diagnostic d'une voiture retirée, auteur d'une action) | La trace reste, sans lien vers la personne |
| `price_points.product_id` sans clé étrangère | L'historique des prix survit au retrait du produit |
| Contraintes d'unicité composées | Un avis par compte et par magasin ; un employé une fois par magasin ; une empreinte sonore par voiture et par état ; un rappel envoyé une seule fois |

## 1. Comptes, géographie, sécurité et notifications

![MPD : comptes et sécurité](images/mpd-a-comptes-geographie-securite.png)

## 2. Référentiel des véhicules et voitures du client

![MPD : véhicules et voitures du client](images/mpd-b-vehicules-voitures-client.png)

## 3. Magasins, équipe, catalogue et avis

![MPD : magasins et catalogue](images/mpd-c-magasins-catalogue.png)

## 4. Pièces et connaissances de diagnostic

![MPD : connaissances de diagnostic](images/mpd-d-connaissances-diagnostic.png)

## 5. Diagnostic, demandes de pièces, contacts et retours

![MPD : diagnostic et demandes](images/mpd-e-diagnostic-demandes-retours.png)
