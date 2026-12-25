# Graph Report - DALIL  (2026-12-25)

## Corpus Check
- 553 files · ~588,292 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 64 file(s) not represented in the graph (top: .ipynb 19, (none) 12, .jsonl 4)

## Summary
- 4689 nodes · 13550 edges · 195 communities (165 shown, 30 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1255 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `91aaddb1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- locale
- account.py
- services/push.py
- collections
- Pipeline de données : traduction et chargement (2)
- shops.py
- classifier.py
- Pipeline : outils communs
- field_validator
- second_opinion.py
- DenseIndex
- hybrid
- api
- fuel.py
- telecharger_sons.py
- VehicleVariant
- Tests de l'API
- Inscription et espace magasin (site)
- pathlib
- auth.py
- docker-compose local
- Chaîne ML et carnets Kaggle (docs)
- json
- t
- titled.ts
- Maintenance.tsx
- react
- Loading
- Essais hybride et point zéro (résultats)
- api.ts
- import_osm.py
- Suivi du projet (SUIVI.md)
- professeur.py
- Source Techniconnexion
- oran_commune
- i18n.ts
- Source L'Argus
- Administration : signalements et journal
- diagrammes.mjs
- construire_deck.js
- Règle hors sujet et audits d'Oran (résultats)
- schemas.py
- Product
- t
- Intégration continue (ci.yml)
- argparse
- csv
- test_corrections_audit_3.py
- Plan référentiel et données
- app/page.tsx
- numpy
- Forums et Techniconnexion (résultats)
- test_notifications.py
- routers/ratings.py
- Voyants et chaîne de diagnostic
- Écran du son moteur
- Consignes du projet (CLAUDE.md)
- Sécurité de DALIL (docs)
- Génération des carnets Kaggle
- models.py
- occasion/page.tsx
- models.py
- preparer_space.py
- Papers.tsx
- test_corrections_audit.py
- Démonstration de soutenance (5 minutes)
- UserVehicle
- team.py
- Application Android (Capacitor)
- public.py
- Blocage après échecs (FailureLock)
- admin.py
- Tests de la chaîne LLM
- test_professeur_eleve.py
- me_delete
- vehicle_papers.py
- sys
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- stackexchange.py
- fiche-telephone.spec.ts
- push_host_ok
- Essais à Oran (protocole)
- @playwright/test
- rerank_with_llm
- media.py
- recalls.py
- translation.py
- pathlib
- Shop
- unicodedata
- test_avis_mecanicien.py
- PartHold
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- demo_soutenance.py
- maintenance.py
- test_notes_avis.py
- recommendation.py
- Lecture d'archives en flux
- get_settings
- generer_mld_mpd.py
- test_entretien.py
- kaggle_run.py
- moteur.js
- login
- Parcours e2e
- Tests Android
- test_equipe_magasin.py
- test_notes_avis.py
- Sauvegardes chiffrées
- Dependabot
- test_serie3.py
- DALIL : diagrammes de cas d'utilisation (UML)
- Application Android DALIL (Capacitor)
- Registre des sources de données (data/SOURCES.md)
- auth.py
- pytest
- DALIL : modèle physique des données (MPD)
- Audit complet de DALIL (24/12/2026)
- Production : durcissement des conteneurs
- Son du moteur et vecteurs (2) (2)
- Icônes Android
- entrainer_sons.py
- Production : service
- @playwright/test
- DALIL : modèle organisationnel des traitements (MOT, Merise)
- docker-compose de production
- Production : base
- notifications.py
- Activité Android
- Clés VAPID
- Loading
- Production : site
- Production : web
- Dossier du mémoire
- middleware.ts
- PartCategory
- signs.py
- Le marché automobile algérien (étude)
- _fill_visit
- Production : contrôles de santé
- main
- test_catalogue_rapide.py
- Geocoder
- test_corrections_audit_2.py
- DALIL : modèle conceptuel des données (MCD, Merise)
- services/ratings.py
- to_french
- En-têtes de sécurité du site
- securite.spec.ts
- Plan : côté magasin
- FailureLock
- production_problems
- test_surete_voyants.py
- test_retours.py
- test_traduction.py
- run.py
- KeywordIndex
- test_papiers.py
- Étape 8 : plan de la chaîne de diagnostic
- test_pieces_de_cote.py
- DALIL : diagrammes de classes (UML)
- test_suivi_demandes.py
- totp_code
- create_token
- clean_explanation
- safe_cell
- cookie_client
- test_demandes_de_piece_limitees_en_debit
- Durcissement du serveur
- Service worker
- Vérification des sauvegardes
- Évaluation avec LLM

## God Nodes (most connected - your core abstractions)
1. `t()` - 240 edges
2. `User` - 226 edges
3. `api()` - 163 edges
4. `Shop` - 151 edges
5. `get_settings()` - 120 edges
6. `PartCategory` - 107 edges
7. `VehicleVariant` - 86 edges
8. `login()` - 78 edges
9. `UserVehicle` - 77 edges
10. `run_diagnosis()` - 61 edges

## Surprising Connections (you probably didn't know these)
- `4. Pièces et connaissances de diagnostic` --references--> `KnowledgeChunk`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `A. À corriger d'abord (sécurité des personnes, confiance, blocages)` --references--> `api()`  [INFERRED]
  docs/audit-20261224.md → frontend/lib/api.ts
- `1. Comptes, géographie, sécurité et notifications` --references--> `OtpCode`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `Boucles (cycles) du modèle` --references--> `_own_session()`  [INFERRED]
  docs/memoire/04-MCD-modele-conceptuel.md → backend/app/routers/public.py
- `Moteur de recommandation des magasins (5 signaux pondérés)` --implements--> `score_shop()`  [INFERRED]
  docs/cahier-des-charges.md → backend/app/services/recommendation.py

## Import Cycles
- 2-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/models.py`
- 3-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/models.py`
- 4-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/services/ratings.py -> backend/app/models.py`
- 4-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/services/shop_reviews.py -> backend/app/models.py`
- 5-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/services/ratings.py -> backend/app/security.py -> backend/app/models.py`
- 5-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/services/shop_reviews.py -> backend/app/security.py -> backend/app/models.py`

## Hyperedges (group relationships)
- **Chaîne LoRA Kaggle → GGUF → llama.cpp** — ml_kaggle_readme_carnet_03_lora_llm, ml_kaggle_readme_carnet_04_fusion_gguf, ml_readme_gguf_q4_k_m, ml_readme_gguf_q8_0, ml_readme_llama_cpp [EXTRACTED 1.00]
- **Choix du modèle de diagnostic sous la règle « aucun recul »** — docs_suivi_règle_aucun_recul, docs_suivi_v3_en_service, docs_suivi_v4_non_retenue, docs_suivi_camembert_non_retenu, docs_suivi_jeux_de_contrôle [EXTRACTED 1.00]
- **Jeux d'évaluation du diagnostic** — ml_results_20261117_1533_hybride_int8_10x256_dev_fr_synthetique, ml_results_20261117_1533_hybride_int8_10x256_demo_cases, ml_results_20261118_1756_audit_keyword_audit_ecriture_oran, ml_results_20261118_1801_controle_avant_keyword_audit_ecriture_oran_controle [EXTRACTED 1.00]
- **Tout le territoire, avis en étoiles, compte mécanicien (05/12/2026)** — docs_suivi_tout_le_territoire, docs_suivi_notes_avis, docs_suivi_compte_mécanicien, backend_app_services_ratings, backend_app_routers_mechanic [EXTRACTED 1.00]
- **Quatre variantes de diagnostic comparées (A, B, C, D)** — ml_readme_variante_a_tf_idf_regression_logistique, ml_readme_variante_b_encodeur_multilingue_affine, ml_readme_variante_c_recherche_modele_de_langage, ml_readme_variante_d_chaine_complete [EXTRACTED 1.00]
- **Authentification et sessions sécurisées** — docs_securite_double_authentification, docs_securite_jetons_jwt, docs_securite_cookie_httponly_csrf, docs_securite_blocage_par_numero, backend_app_security [INFERRED 0.85]
- **Comparaison CamemBERT et TF-IDF sur le classifieur à deux niveaux** — ml_results_20261127_0141_camembert_familles_camembert_familles, ml_results_20261127_0332_camembert_pieces_camembert_pieces, ml_results_20261127_0022_forums_techniconnexion_tfidf_lr_fault_reels [INFERRED 0.85]
- **Conformité et sécurité avant la mise en ligne** — docs_plan_mise_en_ligne_loi_18_07, docs_plan_mise_en_ligne_declaration_anpdp, docs_plan_mise_en_ligne_a_faire_avant_d_ouvrir, docs_securite_reste_a_faire, docs_demo_soutenance_purge_demo [INFERRED 0.85]
- **Progression sur l'écriture d'Oran (audit -> darija -> exemples -> deux niveaux)** — ml_results_20261118_1756_audit_keyword_audit_écriture_d_oran__mots_clés, ml_results_20261118_1805_darija_keyword_normalisation_darija__mots_clés, ml_results_20261118_1817_darija_exemples_keyword_exemples_darija__mots_clés, ml_results_20261124_1205_deux_niveaux_hybride_deux_niveaux_en_hybride [INFERRED 0.85]
- **Progression forums : en service -> V1 -> V2 -> V3 -> V4** — ml_results_20261127_0022_forums_techniconnexion_variante_en_service, ml_results_20261127_0022_forums_techniconnexion_variante_v1_reels_forums, ml_results_20261127_0022_forums_techniconnexion_variante_v2_reels_familles_forums, ml_results_20261127_0111_forums_v3_variante_v3_familles_nettoyees, ml_results_20261127_0132_forums_v4_variante_v4n [INFERRED 0.85]
- **Forums francophones sous accord déclaré, étiquetés par label_quality et anonymisés** — data_sources_largus_forum, data_sources_techniconnexion, data_sources_largus_forum_label_quality, data_sources_largus_forum_anonymisation, data_test_readme_largus_test [INFERRED 0.85]
- **Informations à part jointes au diagnostic (voyants, bruit)** — docs_suivi_voyants, docs_suivi_son_moteur, backend_app_services_diagnosis_sounds, backend_app_services_diagnosis_pipeline [INFERRED 0.85]
- **Intégration de L'Argus (relecture, poids, familles)** — ml_results_20261124_0823_largus_famille_largus_forum, ml_results_20261124_0900_relecture_largus_forum_relecture_etiquettes, ml_results_20261124_0900_relecture_largus_forum_quality_weight, ml_results_20261124_1201_deux_niveaux_reglage_classifieur_deux_niveaux, ml_results_20261124_1201_deux_niveaux_reglage_familles_largus_fort_a0_25_20261124 [INFERRED 0.85]
- **Jeux de contrôle jamais vus (règle de mise en service)** — ml_readme_controle_ecriture_oran, ml_readme_controle_largus, ml_readme_controle_techniconnexion, ml_kaggle_readme_regle_mise_en_service [INFERRED 0.85]
- **Jeux de vrais cas privés (L'Argus, Techniconnexion)** — ml_results_20261127_0022_forums_techniconnexion_largus_test, ml_results_20261127_0022_forums_techniconnexion_largus_controle, ml_results_20261127_0022_forums_techniconnexion_techniconnexion_controle [INFERRED 0.85]
- **Protocole d'évaluation séparant entraînement, réglage et mesure** — data_test_readme_oran_test, data_test_readme_dev_fr_synthetique, data_test_readme_largus_test, docs_cahier_des_charges_variantes_experiences, ml_evaluate [INFERRED 0.85]
- **Série exemples réels L'Argus** — ml_results_20261126_1410_exemples_reels_rapport, ml_results_20261126_1412_exemples_reels_et_cas_rapport, ml_results_20261126_1412_exemples_reels_hybride_rapport, ml_results_20261126_1427_exemples_reels_194_hybride_rapport, ml_results_20261126_1531_reglage_alpha_reels_rapport [INFERRED 0.85]
- **Série d'essais de vitesse (actuel, q400, int8, p6, q600)** — ml_results_20261126_1544_vitesse_actuel_rapport, ml_results_20261126_1604_vitesse_400_int8_rapport, ml_results_20261126_1622_vitesse_400_rapport, ml_results_20261126_1638_vitesse_400_p6_rapport, ml_results_20261126_1652_vitesse_600_rapport [INFERRED 0.85]

## Communities (195 total, 30 thin omitted)

### Community 0 - "locale"
Cohesion: 0.08
Nodes (44): Booklet, BookletPage(), day(), Visit, History(), Answer, MyRequests(), Req (+36 more)

### Community 1 - "account.py"
Cohesion: 0.09
Nodes (39): User, alerts(), _check(), _commit(), contacted_shops(), diagnoses(), fuel_add(), fuel_delete() (+31 more)

### Community 2 - "services/push.py"
Cohesion: 0.07
Nodes (20): PushSubscription, send(), EndpointIn, Keys, push_config(), push_subscribe(), push_test(), push_unsubscribe() (+12 more)

### Community 3 - "collections"
Cohesion: 0.18
Nodes (12): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), brand_name(), engine_of(), fuel_of(), main() (+4 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.09
Nodes (27): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), dump(), export_training(), LicenseError, load_source() (+19 more)

### Community 5 - "shops.py"
Cohesion: 0.06
Nodes (51): garage_of(), _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties(), garages_recommend() (+43 more)

### Community 6 - "classifier.py"
Cohesion: 0.06
Nodes (27): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, fiche_examples(), get_classifier(), load_classifier(), load_examples(), OnnxEncoderClassifier (+19 more)

### Community 7 - "Pipeline : outils communs"
Cohesion: 0.12
Nodes (30): client(), download(), get_json(), Record, collect(), Context, aggregate(), _band() (+22 more)

### Community 8 - "field_validator"
Cohesion: 0.08
Nodes (12): check_password(), _clean_name(), MePatch, normalize_plate(), RegisterIn, shop_name(), ShopPatch, VehicleIn (+4 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.08
Nodes (30): export(), main(), principal_faults(), scrub(), DiagnosisSession, Fault, SecondOpinion, AnswerIn (+22 more)

### Community 10 - "DenseIndex"
Cohesion: 0.13
Nodes (3): DenseIndex, Hit, HybridIndex

### Community 11 - "hybrid"
Cohesion: 0.21
Nodes (5): FakeEmbedder, FakeReranker, hybrid(), encode_query(), _vec()

### Community 12 - "api"
Cohesion: 0.05
Nodes (56): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+48 more)

### Community 13 - "fuel.py"
Cohesion: 0.22
Nodes (8): FuelFill, check_order(), fill_out(), fills(), rise(), segments(), status(), summary()

### Community 14 - "telecharger_sons.py"
Cohesion: 0.12
Nodes (17): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+9 more)

### Community 15 - "VehicleVariant"
Cohesion: 0.07
Nodes (30): Commune, DtcCode, DtcPart, FaultPart, Model, PartReference, VehicleVariant, Wilaya (+22 more)

### Community 16 - "Tests de l'API"
Cohesion: 0.07
Nodes (26): cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes(), test_magasins_demo_marques() (+18 more)

### Community 17 - "Inscription et espace magasin (site)"
Cohesion: 0.10
Nodes (31): FieldForm(), submit(), cleanOpening(), DEFAULT_OPENING, HoursPicker(), Opening, WEEK, PinMap() (+23 more)

### Community 18 - "pathlib"
Cohesion: 0.09
Nodes (28): _table(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), Wilayas et communes d'Algérie (69 wilayas, geo_algerie.json, ODbL) (+20 more)

### Community 19 - "auth.py"
Cohesion: 0.16
Nodes (20): change_password(), _issue(), login(), logout_all(), me_patch(), otp_verify(), register(), _second_factor() (+12 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.11
Nodes (43): test_banc_evaluation(), ranked_parts(), run(), Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu) (+35 more)

### Community 22 - "json"
Cohesion: 0.07
Nodes (27): AnthropicProvider, build_user_message(), LLMProvider, OpenAICompatProvider, _parse_json(), _generateur(), test_schema_du_memoire_a_jour(), build() (+19 more)

### Community 23 - "t"
Cohesion: 0.09
Nodes (42): Cause, DiagnosisFeedback(), send(), DiagnosticResult(), answer(), Family, Part, PartLabel() (+34 more)

### Community 24 - "titled.ts"
Cohesion: 0.07
Nodes (14): generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata (+6 more)

### Community 25 - "Maintenance.tsx"
Cohesion: 0.10
Nodes (28): Data, day(), Draft, Fill, FillForm(), save(), Fuel(), diagnose() (+20 more)

### Community 26 - "react"
Cohesion: 0.06
Nodes (67): Garage, Garages(), GaragesPage(), ShopMap, Offer, Rec, ShopMap, Shops() (+59 more)

### Community 27 - "Loading"
Cohesion: 0.08
Nodes (42): AnswerPrice(), submit(), Claim, errMsg(), Inbox, Shop, ShopAdmin(), respond() (+34 more)

### Community 28 - "Essais hybride et point zéro (résultats)"
Cohesion: 0.16
Nodes (39): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+31 more)

### Community 29 - "api.ts"
Cohesion: 0.11
Nodes (28): Login(), go(), submit(), LoginPage(), PasswordInput(), Saved, errText(), Saved (+20 more)

### Community 30 - "import_osm.py"
Cohesion: 0.09
Nodes (23): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), test_import_osm_brouillons_rejouable_et_liste() (+15 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (29): DALIL en ligne (tunnel Cloudflare), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique, Prise en charge de la darija par lexique (+21 more)

### Community 32 - "professeur.py"
Cohesion: 0.09
Nodes (20): convertir(), en_ligne(), main(), taille_png(), charger_lignes(), consignes(), installer_llama(), lancer_serveur() (+12 more)

### Community 33 - "Source Techniconnexion"
Cohesion: 0.08
Nodes (20): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+12 more)

### Community 34 - "oran_commune"
Cohesion: 0.20
Nodes (11): oran_commune(), _owner(), test_doublon_probable_signale_a_l_administrateur(), test_fermeture_exceptionnelle_et_reconfirmation(), test_fiche_de_l_equipe_proposee_puis_revendiquee_apres_appel(), test_horaires_invalides(), test_inscription_guidee_par_adresse(), test_recherche_adresse_reservee_aux_comptes() (+3 more)

### Community 35 - "i18n.ts"
Cohesion: 0.11
Nodes (16): display, metadata, RootLayout(), viewport, NotFound(), LangProvider(), catalogs, current (+8 more)

### Community 36 - "Source L'Argus"
Cohesion: 0.11
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 37 - "Administration : signalements et journal"
Cohesion: 0.11
Nodes (19): MechanicJob, _date(), _fill(), _job(), job_create(), job_delete(), job_get(), job_out() (+11 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (20): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+12 more)

### Community 39 - "construire_deck.js"
Cohesion: 0.12
Nodes (12): fs, icon(), md, path, pptxgen, RDS, React, ROOT (+4 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "schemas.py"
Cohesion: 0.13
Nodes (20): AnswersRequest, ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso(), LoginIn, OtpVerify (+12 more)

### Community 42 - "Product"
Cohesion: 0.07
Nodes (34): ContactEvent, Feedback, PricePoint, Product, _observe_feedback(), same_address(), _aware(), lowest() (+26 more)

### Community 43 - "t"
Cohesion: 0.08
Nodes (41): Account(), remove(), AccountPage(), CarDash(), CarForm(), report(), save(), Cars() (+33 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "argparse"
Cohesion: 0.09
Nodes (20): clean_name(), _dump(), main(), norm(), variants_for(), _as_list(), _first(), iter_records() (+12 more)

### Community 46 - "csv"
Cohesion: 0.19
Nodes (17): aimechanic(), assign_split(), audioset(), cardiag(), clips_of(), dcase(), decode(), esc50() (+9 more)

### Community 47 - "test_corrections_audit_3.py"
Cohesion: 0.16
Nodes (10): unknown_code(), diag(), test_aujourdhui_est_la_date_de_l_algerie(), test_autre_objet_qu_une_voiture(), test_chaque_piece_a_une_panne_ou_un_code(), test_code_inconnu_traduit_en_arabe(), test_codes_obd_courants_connus_et_forme_des_autres(), test_comparaison_avec_un_objet_reste_une_panne() (+2 more)

### Community 48 - "Plan référentiel et données"
Cohesion: 0.21
Nodes (14): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+6 more)

### Community 49 - "app/page.tsx"
Cohesion: 0.10
Nodes (28): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+20 more)

### Community 50 - "numpy"
Cohesion: 0.05
Nodes (51): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+43 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "test_notifications.py"
Cohesion: 0.21
Nodes (11): ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client(), test_envoi_reel_abonnement_perime_supprime(), test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client(), test_rappels_du_jour_une_seule_fois() (+3 more)

### Community 53 - "routers/ratings.py"
Cohesion: 0.14
Nodes (17): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+9 more)

### Community 54 - "Voyants et chaîne de diagnostic"
Cohesion: 0.05
Nodes (43): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), extract_dtc() (+35 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.12
Nodes (12): CLAUDE.md : consignes pour Claude Code, Application Android Capacitor, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22) (+4 more)

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.11
Nodes (22): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+14 more)

### Community 58 - "Génération des carnets Kaggle"
Cohesion: 0.11
Nodes (13): eleve(), main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement (+5 more)

### Community 59 - "models.py"
Cohesion: 0.05
Nodes (24): Base, get_db(), make_engine(), Embedding, MediaBlob, NotificationSent, RevokedToken, SecurityEvent (+16 more)

### Community 60 - "occasion/page.tsx"
Cohesion: 0.10
Nodes (20): Check, Item, load(), Mark, Saved, UsedCarPage(), fetchCheck(), start() (+12 more)

### Community 61 - "models.py"
Cohesion: 0.03
Nodes (32): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+24 more)

### Community 62 - "preparer_space.py"
Cohesion: 0.32
Nodes (6): main(), assemble(), database_url(), main(), read_env(), secrets_file()

### Community 63 - "Papers.tsx"
Cohesion: 0.14
Nodes (20): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+12 more)

### Community 64 - "test_corrections_audit.py"
Cohesion: 0.09
Nodes (32): ShopBrand, ShopCategory, _copy_card(), _dedupe(), _empty(), linked_columns(), merge(), _rows() (+24 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.15
Nodes (14): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Pas à pas du jour de mise en ligne (+6 more)

### Community 66 - "UserVehicle"
Cohesion: 0.12
Nodes (20): UserVehicle, VehicleTransfer, _plate(), price_watch_add(), PriceWatchIn, transfer_accept(), transfer_create(), _transfer_out() (+12 more)

### Community 67 - "team.py"
Cohesion: 0.12
Nodes (16): ShopMember, _member(), _member_out(), MemberIn, MemberPatch, _perms(), team_activity(), team_add() (+8 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.10
Nodes (23): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+15 more)

### Community 69 - "public.py"
Cohesion: 0.12
Nodes (21): brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers(), diagnosis_get(), dtc() (+13 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.13
Nodes (9): device_id(), RateLimiter, _Req, test_limite_par_appareil_et_plafond_par_adresse(), test_limite_sms_ne_depend_jamais_de_l_appareil(), test_limite_globale_par_adresse(), test_limiteur_ne_grossit_pas_sans_fin(), test_trop_de_sms_pour_un_meme_numero() (+1 more)

### Community 71 - "admin.py"
Cohesion: 0.07
Nodes (31): AdminAction, PlateReport, ShopClaim, admin_actions(), admin_claim(), admin_import(), admin_merge(), admin_metrics() (+23 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.13
Nodes (17): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+9 more)

### Community 73 - "test_professeur_eleve.py"
Cohesion: 0.06
Nodes (18): blend(), BlendedClassifier, part_proba(), avis(), test_causes_autre_rattrapees_par_nom_exact(), test_chaque_piece_a_une_panne_pour_le_melange(), test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(), test_melange_des_classifieurs() (+10 more)

### Community 74 - "me_delete"
Cohesion: 0.11
Nodes (8): AccountDelete, logout(), me_delete(), clear_session_cookie(), current_claims(), _https(), revoke(), set_session_cookie()

### Community 75 - "vehicle_papers.py"
Cohesion: 0.19
Nodes (13): VehicleDocument, _fill_paper(), _own_paper(), paper_add(), paper_update(), PaperIn, papers(), vehicle_out() (+5 more)

### Community 76 - "sys"
Cohesion: 0.18
Nodes (9): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), convert(), _fuzzy(), main(), _slugs() (+1 more)

### Community 77 - "Dépendances du site"
Cohesion: 0.10
Nodes (23): devDependencies, @playwright/test@^1.65.1, @types/leaflet@^1.9.22, @types/node@^26.6.6, @types/react@^19.3.0, @types/react-dom@^19.3.0, typescript@^5.9.3, typescript (+15 more)

### Community 78 - "outils.mjs"
Cohesion: 0.17
Nodes (16): classe(), FK_LABEL, ICI, liens(), OPS, SCHEMA, T, table() (+8 more)

### Community 79 - "Cahier des charges"
Cohesion: 0.06
Nodes (32): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Dépendances ML (torch CPU, transformers) pour recherche hybride, Redis facultatif pour limiteurs partagés, fakeredis en test (+24 more)

### Community 80 - "test_securite.py"
Cohesion: 0.13
Nodes (22): main(), _enable_2fa(), _h(), push_user(), _register(), test_administration_exige_la_double_authentification_si_demandee(), test_alerte_envoyee_aux_administrateurs(), test_ancien_jeton_echange_contre_le_cookie() (+14 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "stackexchange.py"
Cohesion: 0.16
Nodes (10): SourceSpec, collect(), _extract(), _rows(), strip_html(), fault_for(), primary_part_to_fault(), test_panne_type_seulement_si_sans_ambiguite() (+2 more)

### Community 85 - "fiche-telephone.spec.ts"
Cohesion: 0.08
Nodes (14): rows, uniq, constats, mesures, report, changed, newest(), SOURCES (+6 more)

### Community 86 - "push_host_ok"
Cohesion: 0.33
Nodes (3): push_host_ok(), test_abonnement_aux_notifications_vers_une_adresse_quelconque_refuse(), test_services_de_notification_reels_acceptes()

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.22
Nodes (10): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+2 more)

### Community 88 - "@playwright/test"
Cohesion: 0.08
Nodes (21): inscrire(), Utterance, uniq, DB, inscrire(), uniq, inscrire(), phone() (+13 more)

### Community 89 - "rerank_with_llm"
Cohesion: 0.20
Nodes (3): _CallBudget, rerank_with_llm(), _ResponseCache

### Community 90 - "media.py"
Cohesion: 0.12
Nodes (6): clean_jpeg(), DbStorage, Storage, test_erreur_imprevue_sans_details_techniques(), Fichiers envoyés (JPEG nettoyés, bombe zip, XXE), Espace magasin (phases 1 à 4, idées A à E)

### Community 91 - "recalls.py"
Cohesion: 0.22
Nodes (12): KnowledgeChunk, brand_key(), car_identity(), for_car(), _generation_after(), index(), _index(), norm() (+4 more)

### Community 92 - "translation.py"
Cohesion: 0.10
Nodes (14): _clock(), _days(), localize(), _long_phrases(), _lower(), _places(), _range(), table() (+6 more)

### Community 93 - "pathlib"
Cohesion: 0.09
Nodes (20): Commandes du projet, test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), main(), build() (+12 more)

### Community 94 - "Shop"
Cohesion: 0.10
Nodes (19): Shop, _open_status(), family_of(), recommend(), roadside(), specialty_names(), haversine_km(), _hh() (+11 more)

### Community 95 - "unicodedata"
Cohesion: 0.18
Nodes (8): strip_accents(), _any(), cleared_systems(), danger_kind(), _gap(), _plain(), _without_benign(), plain()

### Community 96 - "test_avis_mecanicien.py"
Cohesion: 0.33
Nodes (8): _diag(), _garage_verifie(), _other_wilaya_commune(), _register(), test_autre_piece_export_et_ouverture_a_tous(), test_demande_reponse_et_confidentialite(), test_limites_et_annulation(), _vide()

### Community 97 - "PartHold"
Cohesion: 0.14
Nodes (15): PartHold, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action(), shop_holds() (+7 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 100 - "demo_soutenance.py"
Cohesion: 0.13
Nodes (15): _clear_user(), main(), purge(), run(), _variant(), MaintenanceRecord, MaintenanceVisit, PriceWatch (+7 more)

### Community 101 - "maintenance.py"
Cohesion: 0.13
Nodes (14): _by_kind(), lines(), summary(), _visit_kind(), add_months(), _concerns(), due_count(), due_items() (+6 more)

### Community 102 - "test_notes_avis.py"
Cohesion: 0.31
Nodes (13): order(), S(), test_10_score_maximal_et_raisons_expliquees(), test_1_catalogue_compatible_bat_marque_seule(), test_2_marque_et_famille_battent_famille_seule(), test_3_a_signaux_egaux_le_plus_proche_gagne(), test_4_la_proximite_ne_compense_pas_la_marque(), test_5_fiche_perimee_perd_des_points() (+5 more)

### Community 103 - "recommendation.py"
Cohesion: 0.10
Nodes (22): ProductFitment, SearchEvent, ShopEvent, product_create(), _product_payload(), product_update(), shops_recommend(), ProductIn (+14 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "get_settings"
Cohesion: 0.04
Nodes (37): get_settings(), arabic_content(), broken_link(), health(), impossible_value(), _invalid(), security_layer(), start_warmup() (+29 more)

### Community 106 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (5): construire_schema(), ecrire_mpd_sql(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 107 - "test_entretien.py"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 108 - "kaggle_run.py"
Cohesion: 0.24
Nodes (14): cmd_adapter(), cmd_dataset(), cmd_dataset_camembert(), cmd_dataset_discussions(), cmd_dataset_eleve(), cmd_dataset_sons(), cmd_output(), cmd_push() (+6 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "login"
Cohesion: 0.14
Nodes (17): login(), test_entretiens_a_faire_dans_la_liste_des_voitures(), test_diagnostic_rattache_a_la_voiture_et_historique(), test_profil_obligatoire_et_facultatif(), test_signalement_puis_liberation_du_matricule(), test_suppression_du_compte_efface_voitures_et_profil(), test_voitures_et_matricule_unique(), _variant() (+9 more)

### Community 113 - "test_equipe_magasin.py"
Cohesion: 0.18
Nodes (12): _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi(), test_l_administrateur_dalil_ne_touche_pas_a_l_equipe() (+4 more)

### Community 114 - "test_notes_avis.py"
Cohesion: 0.17
Nodes (16): freshness(), proximity(), rank(), rated(), reliability(), score_shop(), ScoredShop, ShopSignals (+8 more)

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "test_serie3.py"
Cohesion: 0.08
Nodes (35): PartRequest, RequestResponse, my_part_requests(), part_request_create(), request_out(), client_hash(), client_ip(), _trusted_proxy() (+27 more)

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "Application Android DALIL (Capacitor)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

### Community 120 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.07
Nodes (38): Module de collecte collect(ctx) -> Iterator[Record], rejouable, Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), RappelConso (Licence Ouverte Etalab), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`) (+30 more)

### Community 121 - "auth.py"
Cohesion: 0.10
Nodes (16): OtpCode, me(), otp_request(), _role_for(), totp_setup(), OtpRequest, password_without_phone(), _bare_phone() (+8 more)

### Community 122 - "pytest"
Cohesion: 0.40
Nodes (8): _h(), _register(), test_changer_son_mot_de_passe_et_reinitialisation_par_l_administrateur(), test_compte_supprime_libere_le_numero(), test_inscription_puis_connexion(), test_inscription_refusee(), test_matricule_unique_dans_la_base_et_entre_ses_propres_voitures(), test_numero_unique_quel_que_soit_son_ecriture()

### Community 123 - "DALIL : modèle physique des données (MPD)"
Cohesion: 0.25
Nodes (7): 1. Comptes, géographie, sécurité et notifications, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, Choix physiques, DALIL : modèle physique des données (MPD)

### Community 124 - "Audit complet de DALIL (24/12/2026)"
Cohesion: 0.20
Nodes (9): A. À corriger d'abord (sécurité des personnes, confiance, blocages), Audit complet de DALIL (24/12/2026), B. Fonctions qui marchent mal, C. Précision du diagnostic, Ce qui a été contrôlé, D. Arabe, E. Affichage et textes, F. Application Android (+1 more)

### Community 125 - "Production : durcissement des conteneurs"
Cohesion: 0.20
Nodes (10): cap_drop, depends_on, read_only, restart, security_opt, tmpfs, volumes, condition (+2 more)

### Community 126 - "Son du moteur et vecteurs (2) (2)"
Cohesion: 0.27
Nodes (5): build(), __init__(), lin(), main(), read()

### Community 127 - "Icônes Android"
Cohesion: 0.22
Nodes (6): DENSITIES, png(), require, RES, sharp, symbol

### Community 128 - "entrainer_sons.py"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 129 - "Production : service"
Cohesion: 0.22
Nodes (9): build, environment, restart, security_opt, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+1 more)

### Community 130 - "@playwright/test"
Cohesion: 0.08
Nodes (6): WEB_ENV, favicons, out, PUB, symbolInner, @playwright/test

### Community 131 - "DALIL : modèle organisationnel des traitements (MOT, Merise)"
Cohesion: 0.29
Nodes (6): 1. Diagnostic et recherche de pièce, 2. Inscription et validation d'un magasin, 3. Demande de pièce diffusée aux magasins, 4. Pièce mise de côté, 5. Deuxième avis d'un mécanicien, DALIL : modèle organisationnel des traitements (MOT, Merise)

### Community 132 - "docker-compose de production"
Cohesion: 0.25
Nodes (7): services, volumes, cache, caddy_config, caddy_data, pgdata, uploads

### Community 133 - "Production : base"
Cohesion: 0.25
Nodes (8): depends_on, environment, image, ports, restart, volumes, DALIL_DOMAIN, caddy

### Community 134 - "notifications.py"
Cohesion: 0.17
Nodes (6): _bucket(), main(), run(), current(), seasons(), test_saison_du_jour()

### Community 137 - "Loading"
Cohesion: 0.12
Nodes (22): Poster(), PosterPage(), Qr(), Shop, PageLoading(), Loading(), LogoMark(), Delta() (+14 more)

### Community 138 - "Production : site"
Cohesion: 0.33
Nodes (7): build, DALIL_API_INTERNAL, NEXT_PUBLIC_API_URL, WITH_ML, args, context, build

### Community 139 - "Production : web"
Cohesion: 0.29
Nodes (7): web, cap_drop, depends_on, read_only, restart, security_opt, tmpfs

### Community 140 - "Dossier du mémoire"
Cohesion: 0.50
Nodes (3): Dossier du mémoire, Les diagrammes, Régénérer (après une migration ou un changement)

### Community 141 - "middleware.ts"
Cohesion: 0.38
Nodes (6): En-têtes et CSP avec nonce par page, API_ORIGIN, config, csp(), middleware(), proxy()

### Community 142 - "PartCategory"
Cohesion: 0.06
Nodes (32): Brand, PartCategory, CatalogIndex, resolve_category(), resolve_variants(), search_categories(), normalize(), parse_specialties() (+24 more)

### Community 143 - "signs.py"
Cohesion: 0.15
Nodes (8): about_another_object(), fault_scores(), plain(), test_vibration_au_freinage_n_est_pas_un_equilibrage(), test_chaque_piece_a_sa_panne(), test_mots_voisins_ignores(), test_nouvelles_pannes_traduites(), test_piece_nommee_reconnue()

### Community 144 - "Le marché automobile algérien (étude)"
Cohesion: 0.20
Nodes (11): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+3 more)

### Community 145 - "_fill_visit"
Cohesion: 0.27
Nodes (8): today_algiers(), _check_past(), _clean(), _fill_fuel(), _fill_visit(), maintenance_done(), MaintenanceIn, _visit_values()

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 147 - "main"
Cohesion: 0.13
Nodes (11): adapter(), exporter(), __init__(), lire(), lire_corpus(), lots_par_longueur(), main(), haut() (+3 more)

### Community 148 - "test_catalogue_rapide.py"
Cohesion: 0.23
Nodes (11): _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien(), test_import_de_500_lignes_sans_erreur(), test_photo_de_la_devanture(), test_photo_du_produit_envoyee_servie_remplacee_supprimee() (+3 more)

### Community 150 - "test_corrections_audit_2.py"
Cohesion: 0.23
Nodes (13): _import(), _new_shop(), _owner(), test_entretien_selon_le_carburant(), test_etat_ecrit_librement(), test_fiche_magasin_valeurs_refusees_avec_un_message(), test_import_fichiers_reels(), test_import_une_colonne_et_fichiers_refuses() (+5 more)

### Community 151 - "DALIL : modèle conceptuel des données (MCD, Merise)"
Cohesion: 0.33
Nodes (5): 1. Cœur : diagnostic, pièces, véhicules, magasins, 2. Compte client : voitures, carnet, papiers, pleins, sons, revente, dossiers des mécaniciens, 3. Magasin : gérance, équipe, revendication, avis, catalogue, pièces mises de côté, DALIL : modèle conceptuel des données (MCD, Merise), Règles de gestion principales

### Community 152 - "services/ratings.py"
Cohesion: 0.19
Nodes (7): _author(), _aware(), clean_text(), _day(), given_today(), summaries(), verified_stats()

### Community 153 - "to_french"
Cohesion: 0.21
Nodes (10): _ar_word(), fix_typos(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), test_darija_et_arabe_gardent_la_couleur_de_la_fumee(), test_fautes_courantes_corrigees_sans_toucher_au_reste() (+2 more)

### Community 159 - "securite.spec.ts"
Cohesion: 0.33
Nodes (4): RFC-6238, inscrire(), phone(), uniq()

### Community 160 - "Plan : côté magasin"
Cohesion: 0.26
Nodes (12): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+4 more)

### Community 161 - "FailureLock"
Cohesion: 0.21
Nodes (3): FailureLock, test_blocage_par_numero_apres_trop_d_echecs(), test_limiteurs_partages_dans_redis()

### Community 162 - "production_problems"
Cohesion: 0.22
Nodes (7): production_problems(), Settings, decrypt_secret(), _fernet(), test_cle_de_la_double_authentification_separee(), test_reglages_de_production_exigent_la_securite(), test_reglages_de_production_refuses()

### Community 163 - "test_surete_voyants.py"
Cohesion: 0.29
Nodes (6): text_is_dangerous(), test_danger_alerte(), test_entretien_pas_dangereux(), test_pas_de_fausse_alerte(), test_systeme_mis_hors_de_cause(), test_voyant_d_huile_dangereux()

### Community 164 - "test_retours.py"
Cohesion: 0.33
Nodes (7): _client(), _contact(), _recommend(), test_adresse_ip_jamais_conservee(), test_retour_repete_par_le_meme_client_compte_une_fois(), test_retours_de_clients_differents_s_additionnent(), test_retours_limites_en_debit()

### Community 165 - "test_traduction.py"
Cohesion: 0.24
Nodes (5): _error_messages(), _french_texts(), _seed(), test_aucun_texte_des_referentiels_n_est_oublie(), test_conseil_de_plusieurs_voyants_traduit_en_entier()

### Community 166 - "run.py"
Cohesion: 0.40
Nodes (8): summary(), cmd_collect(), cmd_load(), cmd_report(), cmd_translate(), collectors(), main(), path_for()

### Community 167 - "KeywordIndex"
Cohesion: 0.22
Nodes (3): KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 168 - "test_papiers.py"
Cohesion: 0.42
Nodes (7): _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils(), test_magasins_contactes_et_passage_relie_au_magasin(), test_papier_expire_corrige_puis_supprime(), test_papiers_refus_et_voiture_d_un_autre()

### Community 169 - "Étape 8 : plan de la chaîne de diagnostic"
Cohesion: 0.25
Nodes (8): Étape 8 : plan de la chaîne de diagnostic, Cache des réponses de diagnostic, Indicateur de progression, Recherche hybride (Qwen3-Embedding + bge-reranker), Repli automatique si le modèle de langage ne répond pas, Variante D (chaîne complète + modèle affiné), Défaut : reclassement non chargé au démarrage (corrigé), Recherche hybride (vecteurs + reclassement int8)

### Community 170 - "test_pieces_de_cote.py"
Cohesion: 0.29
Nodes (4): boutique(), test_mise_de_cote_confirmee_puis_retiree(), test_refus_annulation_expiration_et_limites(), _uid()

### Community 171 - "DALIL : diagrammes de classes (UML)"
Cohesion: 0.25
Nodes (7): 0. Vue d'ensemble, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, DALIL : diagrammes de classes (UML), Régénérer les diagrammes

### Community 172 - "test_suivi_demandes.py"
Cohesion: 0.48
Nodes (4): _plaquettes(), _shops(), test_client_connecte_voit_les_reponses_triees(), test_sans_compte_avec_le_jeton_seulement()

### Community 173 - "totp_code"
Cohesion: 0.50
Nodes (3): totp_code(), totp_match(), test_code_totp_conforme_a_la_norme()

### Community 187 - "Service worker"
Cohesion: 0.40
Nodes (3): CACHEABLE_API, PAGES, SHELL_URLS

## Knowledge Gaps
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances`, `deploy/docker-compose.prod.yml avec Caddy (https)`, `Refus de démarrer avec des réglages de développement` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1548 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `demo_soutenance.py` to `services/push.py`, `notifications.py`, `fuel.py`, `json`, `react`, `Plan : côté magasin`, `Product`, `numpy`, `Voyants et chaîne de diagnostic`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `models.py`, `UserVehicle`, `vehicle_papers.py`, `media.py`, `recalls.py`, `Shop`, `PartHold`, `maintenance.py`, `recommendation.py`, `get_settings`?**
  _High betweenness centrality (0.192) - this node is a cross-community bridge._
- **Are the 190 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 190 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `locale` be split into smaller, more focused modules?**
  _Cohesion score 0.07607843137254902 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `pathlib` to `Démonstration de soutenance (5 minutes)`, `demo_soutenance.py`, `run.py`, `classifier.py`, `second_opinion.py`, `Loading`, `sys`, `Chaîne ML et carnets Kaggle (docs)`, `json`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `Sécurité de DALIL (docs)`, `Son du moteur et vecteurs (2) (2)`, `models.py`, `import_osm.py`, `Suivi du projet (SUIVI.md)`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 85 inferred relationships involving `Shop` (e.g. with `contacted_shops()` and `_fill_visit()`) actually correct?**
  _`Shop` has 85 INFERRED edges - model-reasoned connections that need verification._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08653846153846154 - nodes in this community are weakly interconnected._