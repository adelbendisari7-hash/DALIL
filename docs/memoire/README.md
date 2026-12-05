# Dossier du mémoire

| Fichier | Contenu |
| --- | --- |
| `DALIL-chapitres-techniques.docx` | Chapitres techniques du mémoire |
| `DALIL-conception-UML-Merise.docx` | **Tout ce qui suit dans un seul document Word**, diagrammes intégrés (36 pages), prêt à copier dans le mémoire |
| `01-cahier-des-charges-allege.md` | Cahier des charges en version courte et bilan de ce qui a été réalisé |
| `02-diagrammes-cas-d-utilisation.md` | Cas d'utilisation (UML) : vue globale et un diagramme par acteur, description textuelle du cas principal |
| `03-diagrammes-de-classes.md` | Diagrammes de classes (UML) : vue d'ensemble et cinq domaines détaillés |
| `04-MCD-modele-conceptuel.md` | MCD (Merise) en trois vues, règles de gestion |
| `05-MLD-modele-logique.md` | MLD : les 50 relations, clés primaires et étrangères, passage du MCD au MLD |
| `06-MPD-modele-physique.md` | MPD : diagrammes des tables PostgreSQL, choix physiques |
| `06-MPD-schema-postgresql.sql` | MPD : script SQL complet de la base |
| `07-MOT-modele-organisationnel.md` | MOT (Merise) : quatre processus, par poste et dans le temps |
| `images/` | Les 24 diagrammes en PNG (pour Word) et en SVG (vectoriel) |
| `sources/` | Ce qui produit les diagrammes et les documents (voir ci-dessous) |

## Les diagrammes

| Type | Images |
| --- | --- |
| Cas d'utilisation | `uc-1` à `uc-6` |
| Classes | `classes-0` (vue d'ensemble), `classes-a` à `classes-e` |
| MCD | `mcd-1` à `mcd-3` |
| MPD | `mpd-a` à `mpd-e` |
| MOT | `mot-1` à `mot-4` |

Les diagrammes de classes, le MLD et le MPD sont **produits à partir du code** (`backend/app/models.py`) : ils décrivent exactement la base actuelle (50 tables, 78 clés étrangères, migration 0031). Les cas d'utilisation, le MCD et le MOT sont dessinés à la main, d'après les écrans et les routes de l'API.

## Régénérer (après une migration ou un changement)

```
cd backend && .venv/Scripts/python ../docs/memoire/sources/generer_mld_mpd.py   # schema.json, MLD, script SQL
cd .. && node docs/memoire/sources/diagrammes.mjs [filtre]                      # images (ex. filtre « mpd »)
python docs/memoire/sources/generer_word.py                                     # document Word (Word installé)
```

- `sources/moteur.js` : moteur de dessin (tourne dans le Chromium de Playwright, déjà installé pour les tests du site).
- `sources/specs-*.mjs` : un fichier par type de diagramme (positions, textes, liens). Pour déplacer une boîte, changer ses coordonnées ou l'ordre des colonnes.
- `sources/outils.mjs` : construit les classes et les tables depuis `schema.json`.
