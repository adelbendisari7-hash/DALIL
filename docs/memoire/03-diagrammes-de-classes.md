# DALIL : diagrammes de classes (UML)

Les classes sont celles du code (`backend/app/models.py`, une classe par table, 50 en tout). Les diagrammes détaillés sont **générés à partir du code** : attributs, types, multiplicités et associations sont exactement ceux de la base. Images PNG et SVG dans `images/`.

**Notation.**
- Attribut : `- nom : Type`, `[0..1]` s'il peut être vide ; l'identifiant est souligné. Les clés étrangères ne sont pas recopiées en attributs : elles sont représentées par les associations.
- Opérations (troisième case) : fonctions des services (`backend/app/services/`) et des routes qui agissent sur la classe. Dans le code, elles sont rangées dans des modules de services plutôt que dans les classes elles-mêmes.
- Multiplicités : `1`, `0..1`, `*` (zéro ou plusieurs), `1..*`.
- Losange noir : composition (la partie disparaît avec le tout, ex. les opérations d'entretien avec le passage au garage). Losange blanc : agrégation.
- Classe grisée, sans attributs : classe d'un autre domaine, montrée pour ses liens.

## 0. Vue d'ensemble

Classes principales, quelques attributs clés et les associations nommées, sur tout le parcours : compte, voiture, diagnostic, pièce, magasin.

![Diagramme de classes : vue d'ensemble](images/classes-0-vue-ensemble.png)

## 1. Comptes, géographie, sécurité et notifications

![Diagramme de classes : comptes et sécurité](images/classes-a-comptes-geographie-securite.png)

`OtpCode`, `RevokedToken`, `SecurityEvent` et `MediaBlob` sont des classes techniques sans association : codes à usage unique, jetons annulés, journal de sécurité (sans adresse IP en clair), photos.

## 2. Référentiel des véhicules et voitures du client

![Diagramme de classes : véhicules et voitures du client](images/classes-b-vehicules-voitures-client.png)

## 3. Magasins, équipe, catalogue et avis

![Diagramme de classes : magasins et catalogue](images/classes-c-magasins-catalogue.png)

Pour la lisibilité, deux liens vers `User` ne sont pas dessinés ici : l'auteur de l'ajout d'un employé (`shop_members.added_by`) et l'auteur d'une action du journal (`shop_activity.user_id`). Ils figurent dans le MPD.

## 4. Pièces et connaissances de diagnostic

![Diagramme de classes : connaissances de diagnostic](images/classes-d-connaissances-diagnostic.png)

`KnowledgeChunk` porte le texte, son vecteur (1 024 dimensions, pgvector) et sa licence, obligatoire.

## 5. Diagnostic, demandes de pièces, contacts et retours

![Diagramme de classes : diagnostic et demandes](images/classes-e-diagnostic-demandes-retours.png)

Allégé pour la lecture : le véhicule et la famille de pièce recopiés dans les contacts et les retours ne sont pas dessinés (ils figurent dans le MPD).

## Régénérer les diagrammes

Voir `README.md` (section « Régénérer ») : après une migration, relancer le générateur pour que les diagrammes suivent le code.
