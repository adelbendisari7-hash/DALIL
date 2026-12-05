# DALIL : modèle logique des données (MLD)

Le MLD traduit le MCD (`04-MCD-modele-conceptuel.md`) en relations. Il est écrit avec les noms réels des tables et des colonnes de la base, pour qu'on retrouve chaque relation dans le code (`backend/app/models.py`) et dans le script du MPD (`06-MPD-schema-postgresql.sql`).

**51 relations**, **84 clés étrangères**. Généré par `docs/memoire/sources/generer_mld_mpd.py` à partir du code : à relancer après chaque migration.

## Notation

- `RELATION (`<ins>clé primaire</ins>`, attribut, #clé_étrangère)` : la clé primaire est soulignée, une clé étrangère est précédée de `#`. Une clé primaire composée de clés étrangères (table d'association) porte les deux marques.
- Sous chaque relation : la table référencée par chaque clé étrangère, et les contraintes d'unicité.

## Règles de passage du MCD au MLD appliquées

1. Chaque entité devient une relation ; son identifiant devient la clé primaire (`id` entier auto-incrémenté, sauf `wilayas.code`, `dtc_codes.code`, `media_blobs.name` et `revoked_tokens.jti`).
2. Une association de cardinalités (x,1)-(x,n) disparaît : la relation du côté (x,1) reçoit une clé étrangère vers l'autre (ex. `products.shop_id`). Une cardinalité minimale 0 donne une clé étrangère qui peut être vide.
3. Une association (x,n)-(x,n) devient une relation dont la clé primaire réunit les deux clés étrangères, et qui garde les attributs portés par l'association (ex. `shop_categories`, `fault_parts`, `request_responses`).
4. Une association réflexive (famille de pièces -> famille parente) donne une clé étrangère vers la même relation (`part_categories.parent_id`).

## Correspondance MCD -> MLD

| Entité ou association du MCD | Relation du MLD |
| --- | --- |
| WILAYA, COMMUNE ; association « appartenir » | `wilayas, communes (communes.wilaya_code)` |
| UTILISATEUR ; « habiter » | `users (users.commune_id)` |
| MARQUE, MODÈLE, VERSION ; « appartenir à », « se décliner en » | `brands, models, vehicle_variants` |
| VOITURE ; « posséder », « être de la version » | `user_vehicles (user_id, variant_id)` |
| PASSAGE AU GARAGE, OPÉRATION D'ENTRETIEN, PAPIER, PLEIN ; « noter », « regrouper », « concerner », « acheter chez », « avoir », « faire le plein » | `maintenance_visits, maintenance_records, vehicle_documents, fuel_fills` |
| EMPREINTE SONORE, CONTRÔLE SONORE | `vehicle_sound_profiles, vehicle_sound_checks` |
| TRANSFERT DE CARNET ; « transmettre », « céder », « accepter » | `vehicle_transfers (from_user_id, accepted_by)` |
| FAMILLE DE PIÈCE ; « être sous-famille de » (réflexive) | `part_categories (parent_id)` |
| RÉFÉRENCE DE PIÈCE ; « désigner », « convenir à » | `part_references (category_id, variant_id)` |
| PANNE TYPE ; association « mettre en cause » (poids) | `faults ; fault_parts` |
| CODE OBD ; association « incriminer » (poids) | `dtc_codes ; dtc_parts` |
| MAGASIN ; « gérer », « se situer dans » | `shops (owner_user_id, commune_id)` |
| association « vendre la marque » ; « vendre la famille » | `shop_brands ; shop_categories` |
| association « travailler pour » (accès, statut) | `shop_members` |
| association « revendiquer » (statut, motif) | `shop_claims` |
| PRODUIT ; « proposer », « être de la famille » ; association « être compatible avec » | `products (shop_id, category_id) ; product_fitments` |
| MISE DE CÔTÉ ; « demander », « recevoir », « concerner » | `part_holds (user_id, shop_id, product_id)` |
| association « noter » (étoiles, accueil, commentaire, réponse...) | `shop_ratings (shop_id, user_id), unique par couple` |
| DIAGNOSTIC ; « lancer », « concerner », « porter sur » | `diagnosis_sessions (user_id, user_vehicle_id, mechanic_job_id ; variant_id, non dessiné)` |
| DEMANDE DE PIÈCE ; « émettre », « être issue de », « porter sur » ; association « répondre » | `part_requests ; request_responses` |
| DOSSIER MÉCANICIEN ; « suivre » | `mechanic_jobs (mechanic_user_id)` |
| DEUXIÈME AVIS ; « porter sur » (le diagnostic), « donner » (le mécanicien) | `second_opinions (session_id unique, mechanic_user_id ; user_id, wilaya_code, fault_id, category_id, non dessinés : l'auteur est celui qui a lancé le diagnostic, la wilaya est la sienne)` |
| association « suivre le prix » (prix de référence) | `price_watches (user_id, category_id ; variant_id facultatif)` |
| SIGNALEMENT DE MATRICULE ; « signaler » | `plate_reports (reporter_user_id)` |
| Données hors MCD : base de connaissances, historique et traces d'usage | `knowledge_chunks, price_points, contact_events, feedback, shop_events, search_events, shop_activity, vehicle_requests` |
| Données techniques (sécurité, notifications, photos) | `otp_codes, revoked_tokens, security_events, admin_actions, push_subscriptions, notifications_sent, media_blobs` |

## Géographie

**wilayas** (<ins>code</ins>, nom_fr, nom_ar, active, lat, lng, bbox)

- *Les 69 wilayas (découpage de 2026), avec le centre et le cadre de la carte.*

**communes** (<ins>id</ins>, code, #wilaya_code, nom_fr, nom_ar, lat, lng)

- *Communes de chaque wilaya.*
- `wilaya_code` -> `wilayas.code`, obligatoire
- `code` unique

## Comptes, sécurité et notifications

**users** (<ins>id</ins>, phone, password_hash, role, name, first_name, last_name, email, #commune_id, birth_date, lang, consent_at, created_at, phone_verified_at, token_version, totp_secret, totp_enabled_at, totp_last_step, totp_backup_codes)

- *Comptes : automobiliste, mécanicien, gérant de magasin, administrateur.*
- `commune_id` -> `communes.id`
- `phone` unique

**otp_codes** (<ins>id</ins>, phone, code_hash, expires_at, attempts, used)

- *Codes à usage unique envoyés par SMS (empreinte seulement).*

**revoked_tokens** (<ins>jti</ins>, expires_at)

- *Jetons de connexion annulés avant leur expiration.*

**security_events** (<ins>id</ins>, kind, client_hash, user_id, detail, created_at)

- *Journal de sécurité (échecs de connexion, blocages, changements de rôle).*

**admin_actions** (<ins>id</ins>, #user_id, action, target, details, created_at)

- *Journal des actions des administrateurs.*
- `user_id` -> `users.id`, obligatoire

**push_subscriptions** (<ins>id</ins>, #user_id, endpoint, p256dh, auth, created_at, last_ok_at)

- *Téléphones qui acceptent les notifications.*
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- `endpoint` unique

**notifications_sent** (<ins>id</ins>, #user_id, key, created_at)

- *Rappels déjà envoyés (chacun une seule fois).*
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- (user_id, key) unique

**media_blobs** (<ins>name</ins>, kind, data, created_at)

- *Photos rangées dans la base (JPEG nettoyé).*

## Référentiel des véhicules

**brands** (<ins>id</ins>, name, country, priority)

- *Marques.*
- `name` unique

**models** (<ins>id</ins>, #brand_id, name, pilot, priority)

- *Modèles d'une marque.*
- `brand_id` -> `brands.id`, obligatoire
- (brand_id, name) unique

**vehicle_variants** (<ins>id</ins>, #model_id, year_from, year_to, engine, fuel)

- *Versions d'un modèle : années, motorisation, carburant.*
- `model_id` -> `models.id`, obligatoire

## Voitures du client

**user_vehicles** (<ins>id</ins>, #user_id, plate, #variant_id, year, label, nickname, mileage_km, vin, created_at)

- *Voiture d'un client, matricule unique dans toute la base.*
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- `variant_id` -> `vehicle_variants.id`
- `plate` unique

**plate_reports** (<ins>id</ins>, plate, #reporter_user_id, message, status, created_at, resolved_at)

- *Signalement d'un matricule déjà enregistré par un autre compte.*
- `reporter_user_id` -> `users.id`, suppression : SET NULL

**vehicle_transfers** (<ins>id</ins>, #user_vehicle_id, #from_user_id, code_hash, include_prices, status, expires_at, #accepted_by, accepted_at, created_at)

- *Carnet transmis à l'acheteur lors d'une revente.*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE
- `from_user_id` -> `users.id`, suppression : SET NULL
- `accepted_by` -> `users.id`, suppression : SET NULL

**maintenance_visits** (<ins>id</ins>, #user_vehicle_id, done_on, km, price, place, note, #shop_id, created_at)

- *Passage au garage noté dans le carnet d'entretien.*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE
- `shop_id` -> `shops.id`, suppression : SET NULL

**maintenance_records** (<ins>id</ins>, #user_vehicle_id, #visit_id, item, label, km, done_on, created_at)

- *Opération d'entretien (vidange, courroie...).*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE
- `visit_id` -> `maintenance_visits.id`, suppression : CASCADE

**vehicle_documents** (<ins>id</ins>, #user_vehicle_id, kind, done_on, valid_until, provider, price, note, created_at)

- *Contrôle technique et assurance, avec leur date de fin.*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE

**fuel_fills** (<ins>id</ins>, #user_vehicle_id, done_on, km, liters, price, full, station, created_at)

- *Pleins de carburant (calcul de la consommation).*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE

**vehicle_sound_profiles** (<ins>id</ins>, #user_vehicle_id, state, takes, profile, created_at, updated_at)

- *Empreinte sonore du moteur en bon état.*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE
- (user_vehicle_id, state) unique

**vehicle_sound_checks** (<ins>id</ins>, #user_vehicle_id, state, score, verdict, details, created_at)

- *Contrôle d'un nouvel enregistrement contre l'empreinte.*
- `user_vehicle_id` -> `user_vehicles.id`, obligatoire, suppression : CASCADE

**price_watches** (<ins>id</ins>, #user_id, #category_id, #variant_id, reference_price, created_at)

- *Pièces dont le client suit le prix.*
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`, obligatoire
- `variant_id` -> `vehicle_variants.id`
- (user_id, category_id) unique

## Pièces et connaissances de diagnostic

**part_categories** (<ins>id</ins>, slug, #parent_id, name_fr, name_ar, synonyms, pilot)

- *Taxonomie des pièces (familles et sous-familles, synonymes).*
- `parent_id` -> `part_categories.id`
- `slug` unique

**part_references** (<ins>id</ins>, #category_id, #variant_id, oem_ref, part_brand, source, verified_at)

- *Références exactes des pièces (lues, jamais générées).*
- `category_id` -> `part_categories.id`, obligatoire
- `variant_id` -> `vehicle_variants.id`, obligatoire

**faults** (<ins>id</ins>, slug, name_fr, system, severity, description, do_not_drive, fuel)

- *Pannes types.*
- `slug` unique

**fault_parts** (<ins>#fault_id</ins>, <ins>#category_id</ins>, weight)

- *Lien panne -> pièces, avec un poids.*
- `fault_id` -> `faults.id`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`, obligatoire

**dtc_codes** (<ins>code</ins>, title_fr, title_en, description, causes, symptoms, source)

- *Codes défaut OBD-II expliqués en français.*

**dtc_parts** (<ins>#code</ins>, <ins>#category_id</ins>, weight)

- *Lien code OBD -> pièces, avec un poids.*
- `code` -> `dtc_codes.code`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`, obligatoire

**knowledge_chunks** (<ins>id</ins>, source, lang, text, text_original, embedding, metadata, license)

- *Base de connaissances de la recherche (texte, vecteur, licence).*

## Magasins et catalogue

**shops** (<ins>id</ins>, name, phone, whatsapp, #commune_id, lat, lng, address, landmark, hours, opening, closed_until, closed_note, reject_reason, shop_type, specialties, parts_origin, sale_mode, photo_url, status, source, osm_id, surveyor, visited_at, verified_at, #owner_user_id, is_demo, survey, created_at, updated_at)

- *Magasins de pièces, casses, pneus et garages.*
- `commune_id` -> `communes.id`
- `owner_user_id` -> `users.id`
- `phone` unique
- `osm_id` unique

**shop_claims** (<ins>id</ins>, #shop_id, #user_id, status, reason, created_at, resolved_at)

- *Revendication d'une fiche créée par l'équipe.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE

**shop_members** (<ins>id</ins>, #shop_id, #user_id, permissions, status, #added_by, created_at)

- *Employés d'un magasin et leurs accès.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- `added_by` -> `users.id`, suppression : SET NULL
- (shop_id, user_id) unique

**shop_activity** (<ins>id</ins>, #shop_id, #user_id, action, target, created_at)

- *Journal du magasin, lu par le gérant.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `user_id` -> `users.id`, suppression : SET NULL

**shop_brands** (<ins>#shop_id</ins>, <ins>#brand_id</ins>, source, confirmed_at)

- *Marques vendues par un magasin.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `brand_id` -> `brands.id`, obligatoire

**shop_categories** (<ins>#shop_id</ins>, <ins>#category_id</ins>, source, confidence, confirmed_at)

- *Familles de pièces vendues par un magasin.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`, obligatoire

**products** (<ins>id</ins>, #shop_id, #category_id, title, oem_ref, part_brand, condition, price, in_stock, photo_url, updated_at, price_confirmed_at)

- *Catalogue : produits d'un magasin.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`, obligatoire

**product_fitments** (<ins>#product_id</ins>, <ins>#variant_id</ins>)

- *Compatibilité produit -> version de véhicule.*
- `product_id` -> `products.id`, obligatoire, suppression : CASCADE
- `variant_id` -> `vehicle_variants.id`, obligatoire

**price_points** (<ins>id</ins>, product_id, #shop_id, #category_id, condition, price, recorded_at)

- *Historique des prix.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`, obligatoire

**part_holds** (<ins>id</ins>, #shop_id, #product_id, #user_id, title, price, code, until, status, answered_at, created_at)

- *Pièce mise de côté pour un client.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `product_id` -> `products.id`, suppression : SET NULL
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE

**shop_ratings** (<ins>id</ins>, #shop_id, #user_id, stars, welcome, comment, verified, reply, reply_at, reported_at, report_reason, hidden_at, hidden_reason, created_at, updated_at)

- *Notes en étoiles et avis.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- (shop_id, user_id) unique

**shop_events** (<ins>id</ins>, #shop_id, kind, client_hash, created_at)

- *Statistiques : apparitions et fiches ouvertes.*
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE

**search_events** (<ins>id</ins>, #category_id, #brand_id, lat, lng, offers, created_at)

- *Pièces cherchées près d'un lieu (sans donnée personnelle).*
- `category_id` -> `part_categories.id`, obligatoire
- `brand_id` -> `brands.id`

## Diagnostic, demandes et retours

**diagnosis_sessions** (<ins>id</ins>, #user_id, #variant_id, #user_vehicle_id, #mechanic_job_id, input_text, lang, dtc_codes, answers, warning_lights, engine_sound, result_json, retrieved_chunk_ids, model_version, created_at, access_token)

- *Trace de chaque diagnostic (texte, résultat, version du modèle).*
- `user_id` -> `users.id`
- `variant_id` -> `vehicle_variants.id`
- `user_vehicle_id` -> `user_vehicles.id`, suppression : SET NULL
- `mechanic_job_id` -> `mechanic_jobs.id`, suppression : SET NULL

**part_requests** (<ins>id</ins>, #session_id, #user_id, #variant_id, #category_id, status, #mechanic_job_id, created_at, token, seen_at, photo_url)

- *Demande de pièce diffusée aux magasins.*
- `session_id` -> `diagnosis_sessions.id`
- `user_id` -> `users.id`
- `variant_id` -> `vehicle_variants.id`
- `category_id` -> `part_categories.id`, obligatoire
- `mechanic_job_id` -> `mechanic_jobs.id`, suppression : SET NULL

**request_responses** (<ins>#request_id</ins>, <ins>#shop_id</ins>, available, price, notified_at, responded_at)

- *Réponse d'un magasin à une demande.*
- `request_id` -> `part_requests.id`, obligatoire, suppression : CASCADE
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE

**contact_events** (<ins>id</ins>, #session_id, #shop_id, #category_id, #variant_id, channel, client_hash, created_at)

- *Appel, WhatsApp ou itinéraire vers un magasin.*
- `session_id` -> `diagnosis_sessions.id`
- `shop_id` -> `shops.id`, obligatoire, suppression : CASCADE
- `category_id` -> `part_categories.id`
- `variant_id` -> `vehicle_variants.id`

**feedback** (<ins>id</ins>, #session_id, #shop_id, #category_id, part_found, diagnosis_correct, comment, client_hash, created_at)

- *Retours : pièce trouvée, diagnostic juste.*
- `session_id` -> `diagnosis_sessions.id`
- `shop_id` -> `shops.id`, suppression : CASCADE
- `category_id` -> `part_categories.id`

**vehicle_requests** (<ins>id</ins>, brand, model, year, engine, client_hash, created_at)

- *Véhicules absents du référentiel, demandés par les utilisateurs.*

**mechanic_jobs** (<ins>id</ins>, #mechanic_user_id, plate, #variant_id, label, client_first_name, problem, mileage_km, status, created_at, updated_at, done_at)

- *Voiture d'un client chez un mécanicien.*
- `mechanic_user_id` -> `users.id`, obligatoire, suppression : CASCADE
- `variant_id` -> `vehicle_variants.id`

**second_opinions** (<ins>id</ins>, #session_id, #user_id, #wilaya_code, question, status, #mechanic_user_id, verdict, #fault_id, #category_id, note, created_at, answered_at, seen_at)

- *Deuxième avis d'un mécanicien sur un diagnostic.*
- `session_id` -> `diagnosis_sessions.id`, obligatoire, suppression : CASCADE
- `user_id` -> `users.id`, obligatoire, suppression : CASCADE
- `wilaya_code` -> `wilayas.code`
- `mechanic_user_id` -> `users.id`, suppression : SET NULL
- `fault_id` -> `faults.id`
- `category_id` -> `part_categories.id`
- `session_id` unique
