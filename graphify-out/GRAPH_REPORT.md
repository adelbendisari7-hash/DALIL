# Graph Report - DALIL  (2026-12-25)

## Corpus Check
- 553 files · ~586,857 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 63 file(s) not represented in the graph (top: .ipynb 18, (none) 12, .jsonl 4)

## Summary
- 4679 nodes · 13533 edges · 177 communities (149 shown, 28 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1252 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3521ca0e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- locale
- account.py
- services/push.py
- re
- Pipeline de données : traduction et chargement (2)
- shops.py
- classifier.py
- Pipeline : outils communs
- field_validator
- second_opinion.py
- Recherche dense (index de vecteurs)
- test_retrieval_hybride.py
- api
- UserVehicle
- telecharger_sons.py
- models.py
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
- SecurityEvent
- occasion/page.tsx
- models.py
- preparer_space.py
- Papers.tsx
- test_corrections_audit.py
- Démonstration de soutenance (5 minutes)
- UserVehicle
- sqlalchemy_orm
- Application Android (Capacitor)
- public.py
- Blocage après échecs (FailureLock)
- Shop
- Tests de la chaîne LLM
- pathlib
- client_ip
- vehicle_papers.py
- sys
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- taxonomy_map.py
- fiche-telephone.spec.ts
- routers/push.py
- Essais à Oran (protocole)
- @playwright/test
- llm.py
- test_catalogue_rapide.py
- recalls.py
- translation.py
- export_retours.py
- diagnosis
- normalize
- test_avis_mecanicien.py
- run_diagnosis
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- CommuneFinder
- maintenance.py
- test_notes_avis.py
- recommendation.py
- Lecture d'archives en flux
- arabic_content
- generer_mld_mpd.py
- test_entretien.py
- kaggle_run.py
- moteur.js
- sounds.py
- Parcours e2e
- Tests Android
- test_equipe_magasin.py
- Skill « ajouter-source-donnees »
- Sauvegardes chiffrées
- Dependabot
- get_settings
- DALIL : diagrammes de cas d'utilisation (UML)
- Application Android DALIL (Capacitor)
- Registre des sources de données (data/SOURCES.md)
- security.py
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
- Embedding
- Le marché automobile algérien (étude)
- _fill_visit
- Production : contrôles de santé
- main
- normalize_plate
- Geocoder
- AnswerIn
- DALIL : modèle conceptuel des données (MCD, Merise)
- test_professeur_eleve.py
- check_opening
- En-têtes de sécurité du site
- securite.spec.ts
- Installer DALIL sur un nouveau PC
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
- `1. Comptes, géographie, sécurité et notifications` --references--> `MediaBlob`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `Boucles (cycles) du modèle` --references--> `_own_session()`  [INFERRED]
  docs/memoire/04-MCD-modele-conceptuel.md → backend/app/routers/public.py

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

## Communities (177 total, 28 thin omitted)

### Community 0 - "locale"
Cohesion: 0.08
Nodes (44): Booklet, BookletPage(), day(), Visit, History(), Answer, MyRequests(), Req (+36 more)

### Community 1 - "account.py"
Cohesion: 0.07
Nodes (44): _check(), _commit(), contacted_shops(), diagnoses(), _fill_paper(), fuel_delete(), fuel_list(), fuel_update() (+36 more)

### Community 2 - "services/push.py"
Cohesion: 0.12
Nodes (12): send(), push_config(), _deliver(), deliver_now(), enabled(), notify(), once(), public_key() (+4 more)

### Community 3 - "re"
Cohesion: 0.12
Nodes (19): _norm_ar(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), brand_name() (+11 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.09
Nodes (32): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), dump(), export_training(), LicenseError, load_source() (+24 more)

### Community 5 - "shops.py"
Cohesion: 0.05
Nodes (56): User, garage_of(), _can_see(), catalog_template(), contact_event(), feedback(), garage_specialties(), garages_recommend() (+48 more)

### Community 6 - "classifier.py"
Cohesion: 0.08
Nodes (16): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, load_examples(), OnnxEncoderClassifier, train_baseline(), _EncodeurFamilles, test_alpha_nul_rend_le_classifieur_de_base() (+8 more)

### Community 7 - "Pipeline : outils communs"
Cohesion: 0.09
Nodes (29): client(), download(), get_json(), Record, collectors(), collect(), aggregate(), _band() (+21 more)

### Community 8 - "field_validator"
Cohesion: 0.10
Nodes (9): check_password(), _clean_name(), MePatch, RegisterIn, shop_name(), ShopIn, ShopPatch, VehicleIn (+1 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.13
Nodes (18): Fault, SecondOpinion, opinion_answer(), opinion_ask(), opinion_cancel(), opinion_get(), opinions_list(), answer() (+10 more)

### Community 10 - "Recherche dense (index de vecteurs)"
Cohesion: 0.07
Nodes (10): Embedder, get_embedder(), get_reranker(), _load(), Reranker, DenseIndex, Hit, HybridIndex (+2 more)

### Community 11 - "test_retrieval_hybride.py"
Cohesion: 0.09
Nodes (15): get_index(), _diag(), FakeEmbedder, FakeReranker, hybrid(), test_cache_de_l_index_partage_entre_deux_bases(), test_garde_fou_vectoriel_absent_en_mode_mots_cles(), test_garde_fou_vectoriel_du_domaine() (+7 more)

### Community 12 - "api"
Cohesion: 0.05
Nodes (56): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+48 more)

### Community 13 - "UserVehicle"
Cohesion: 0.10
Nodes (21): today_algiers(), FuelFill, _fill_fuel(), fuel_add(), FuelIn, check_order(), fill_out(), fills() (+13 more)

### Community 14 - "telecharger_sons.py"
Cohesion: 0.12
Nodes (17): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+9 more)

### Community 15 - "models.py"
Cohesion: 0.04
Nodes (82): Base, Brand, Commune, DtcCode, DtcPart, FaultPart, KnowledgeChunk, MediaBlob (+74 more)

### Community 16 - "Tests de l'API"
Cohesion: 0.06
Nodes (33): cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes(), test_magasins_demo_marques() (+25 more)

### Community 17 - "Inscription et espace magasin (site)"
Cohesion: 0.10
Nodes (31): FieldForm(), submit(), cleanOpening(), DEFAULT_OPENING, HoursPicker(), Opening, WEEK, PinMap() (+23 more)

### Community 18 - "pathlib"
Cohesion: 0.08
Nodes (30): _norm(), test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text() (+22 more)

### Community 19 - "auth.py"
Cohesion: 0.09
Nodes (34): OtpCode, AccountDelete, change_password(), _issue(), login(), logout(), logout_all(), me() (+26 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.10
Nodes (44): test_banc_evaluation(), ranked_parts(), run(), Carnet 04_fusion_gguf, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), CamemBERT (familles et pièces), Contrôle d'écriture d'Oran (20 cas, jamais vu) (+36 more)

### Community 22 - "json"
Cohesion: 0.08
Nodes (25): fiche_examples(), _generateur(), test_schema_du_memoire_a_jour(), build(), explanation(), french_examples(), seed_rows(), load_cases() (+17 more)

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
Cohesion: 0.10
Nodes (21): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), safe_cell() (+13 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (31): DALIL en ligne (tunnel Cloudflare), Recherche hybride (Qwen3-Embedding + bge-reranker), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique (+23 more)

### Community 32 - "professeur.py"
Cohesion: 0.09
Nodes (20): convertir(), en_ligne(), main(), taille_png(), charger_lignes(), consignes(), installer_llama(), lancer_serveur() (+12 more)

### Community 33 - "Source Techniconnexion"
Cohesion: 0.08
Nodes (23): Context, SourceSpec, _plain(), author_solution(), collect(), domain(), is_diagnostic(), label() (+15 more)

### Community 34 - "oran_commune"
Cohesion: 0.11
Nodes (22): oran_commune(), _clio(), _register(), test_demande_de_piece_au_nom_du_garage(), test_suppression_du_compte_efface_les_voitures_des_clients(), test_type_de_compte_a_l_inscription(), test_voitures_des_clients_et_historique(), _owner() (+14 more)

### Community 35 - "i18n.ts"
Cohesion: 0.11
Nodes (16): display, metadata, RootLayout(), viewport, NotFound(), LangProvider(), catalogs, current (+8 more)

### Community 36 - "Source L'Argus"
Cohesion: 0.11
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 37 - "Administration : signalements et journal"
Cohesion: 0.09
Nodes (32): DiagnosisSession, MechanicJob, PartRequest, RequestResponse, _date(), _fill(), _job(), job_create() (+24 more)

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
Cohesion: 0.12
Nodes (21): AnswersRequest, ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso(), LoginIn, OtpRequest (+13 more)

### Community 42 - "Product"
Cohesion: 0.06
Nodes (39): main(), purge(), run(), _variant(), ContactEvent, Feedback, PricePoint, Product (+31 more)

### Community 43 - "t"
Cohesion: 0.08
Nodes (41): Account(), remove(), AccountPage(), CarDash(), CarForm(), report(), save(), Cars() (+33 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "argparse"
Cohesion: 0.11
Nodes (15): clean_name(), _dump(), main(), norm(), variants_for(), _as_list(), _first(), iter_records() (+7 more)

### Community 46 - "csv"
Cohesion: 0.12
Nodes (21): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), aimechanic(), assign_split(), audioset(), cardiag() (+13 more)

### Community 47 - "test_corrections_audit_3.py"
Cohesion: 0.06
Nodes (22): unknown_code(), about_another_object(), fault_scores(), plain(), _table(), localize(), _places(), diag() (+14 more)

### Community 48 - "Plan référentiel et données"
Cohesion: 0.20
Nodes (15): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+7 more)

### Community 49 - "app/page.tsx"
Cohesion: 0.10
Nodes (28): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+20 more)

### Community 50 - "numpy"
Cohesion: 0.06
Nodes (44): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+36 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "test_notifications.py"
Cohesion: 0.17
Nodes (14): PushSubscription, ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client(), test_envoi_reel_abonnement_perime_supprime(), test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client() (+6 more)

### Community 53 - "routers/ratings.py"
Cohesion: 0.09
Nodes (24): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+16 more)

### Community 54 - "Voyants et chaîne de diagnostic"
Cohesion: 0.07
Nodes (23): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), normalize() (+15 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.17
Nodes (6): CLAUDE.md : consignes pour Claude Code, Application Android Capacitor, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), Application mobile et PWA (APK sans secret, version commerciale https), Application Android (Capacitor) et PWA, GRAPH_REPORT.md

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.11
Nodes (22): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+14 more)

### Community 58 - "Génération des carnets Kaggle"
Cohesion: 0.09
Nodes (18): export(), eleve(), main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnet 05_vecteurs (+10 more)

### Community 59 - "SecurityEvent"
Cohesion: 0.12
Nodes (15): RevokedToken, SecurityEvent, start_daily_loop(), loop(), purge_security_data(), test_conservation_du_journal_limitee(), test_journal_de_securite_et_alertes(), 0. Vue d'ensemble (+7 more)

### Community 60 - "occasion/page.tsx"
Cohesion: 0.10
Nodes (20): Check, Item, load(), Mark, Saved, UsedCarPage(), fetchCheck(), start() (+12 more)

### Community 61 - "models.py"
Cohesion: 0.03
Nodes (32): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+24 more)

### Community 62 - "preparer_space.py"
Cohesion: 0.22
Nodes (9): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+1 more)

### Community 63 - "Papers.tsx"
Cohesion: 0.14
Nodes (20): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+12 more)

### Community 64 - "test_corrections_audit.py"
Cohesion: 0.12
Nodes (21): ShopBrand, ShopClaim, _copy_card(), _dedupe(), _empty(), linked_columns(), merge(), _rows() (+13 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.15
Nodes (14): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Pas à pas du jour de mise en ligne (+6 more)

### Community 66 - "UserVehicle"
Cohesion: 0.18
Nodes (16): _clear_user(), MaintenanceVisit, UserVehicle, VehicleTransfer, _plate(), transfer_accept(), transfer_preview(), vehicle_label() (+8 more)

### Community 67 - "sqlalchemy_orm"
Cohesion: 0.06
Nodes (35): get_db(), make_engine(), PartHold, ShopActivity, ShopMember, hold_cancel(), hold_create(), HoldAction (+27 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.10
Nodes (23): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+15 more)

### Community 69 - "public.py"
Cohesion: 0.17
Nodes (16): brands(), categories(), communes(), diagnosis_get(), dtc(), _flat(), models(), _own_session() (+8 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.11
Nodes (10): FailureLock, RateLimiter, _Req, test_limite_par_appareil_et_plafond_par_adresse(), test_limite_sms_ne_depend_jamais_de_l_appareil(), test_limite_globale_par_adresse(), test_limiteur_ne_grossit_pas_sans_fin(), test_limiteurs_partages_dans_redis() (+2 more)

### Community 71 - "Shop"
Cohesion: 0.04
Nodes (60): AdminAction, PlateReport, Shop, VehicleRequest, admin_actions(), admin_claim(), admin_import(), admin_merge() (+52 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.16
Nodes (16): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+8 more)

### Community 73 - "pathlib"
Cohesion: 0.08
Nodes (23): blend(), BlendedClassifier, load_classifier(), part_proba(), test_chargement_du_fichier(), Commandes du projet, main(), assembler() (+15 more)

### Community 74 - "client_ip"
Cohesion: 0.11
Nodes (10): security_layer(), client_ip(), current_claims(), device_id(), _https(), set_session_cookie(), _trusted_proxy(), test_adresse_du_client_derriere_le_frontal() (+2 more)

### Community 75 - "vehicle_papers.py"
Cohesion: 0.18
Nodes (10): VehicleDocument, alerts(), papers(), vehicle_booklet(), vehicle_out(), alerts(), current(), doc_out() (+2 more)

### Community 76 - "sys"
Cohesion: 0.17
Nodes (10): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), convert(), _fuzzy(), main(), _slugs() (+2 more)

### Community 77 - "Dépendances du site"
Cohesion: 0.10
Nodes (23): devDependencies, @playwright/test@^1.65.1, @types/leaflet@^1.9.22, @types/node@^26.6.6, @types/react@^19.3.0, @types/react-dom@^19.3.0, typescript@^5.9.3, typescript (+15 more)

### Community 78 - "outils.mjs"
Cohesion: 0.17
Nodes (16): classe(), FK_LABEL, ICI, liens(), OPS, SCHEMA, T, table() (+8 more)

### Community 79 - "Cahier des charges"
Cohesion: 0.08
Nodes (25): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Dépendances ML (torch CPU, transformers) pour recherche hybride, Redis facultatif pour limiteurs partagés, fakeredis en test, OpenStreetMap magasins (ODbL), Cahier des charges DALIL, Acteurs et parcours (automobiliste, mécanicien, magasin, administrateur), API REST /api/v1, Architecture : une API, trois moteurs, une base PostgreSQL/PostGIS/pgvector (+17 more)

### Community 80 - "test_securite.py"
Cohesion: 0.08
Nodes (33): main(), production_problems(), Settings, decrypt_secret(), totp_code(), totp_match(), clean_explanation(), cookie_client() (+25 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "taxonomy_map.py"
Cohesion: 0.21
Nodes (11): collect(), categories_fr(), family_fr(), _match(), _norm(), primary_part_to_fault(), taxonomy(), test_chaque_source_a_sa_fiche_et_sa_licence() (+3 more)

### Community 85 - "fiche-telephone.spec.ts"
Cohesion: 0.08
Nodes (14): rows, uniq, constats, mesures, report, changed, newest(), SOURCES (+6 more)

### Community 86 - "routers/push.py"
Cohesion: 0.19
Nodes (6): EndpointIn, Keys, push_subscribe(), push_test(), push_unsubscribe(), SubscriptionIn

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.22
Nodes (10): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+2 more)

### Community 88 - "@playwright/test"
Cohesion: 0.08
Nodes (21): inscrire(), Utterance, uniq, DB, inscrire(), uniq, inscrire(), phone() (+13 more)

### Community 89 - "llm.py"
Cohesion: 0.09
Nodes (16): AnthropicProvider, build_user_message(), _CallBudget, get_llm(), LLMProvider, OpenAICompatProvider, _parse_json(), rerank_with_llm() (+8 more)

### Community 90 - "test_catalogue_rapide.py"
Cohesion: 0.06
Nodes (29): clean_jpeg(), DbStorage, Storage, _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien() (+21 more)

### Community 91 - "recalls.py"
Cohesion: 0.16
Nodes (13): check(), checklist(), maintenance_due(), brand_key(), car_identity(), for_car(), _generation_after(), index() (+5 more)

### Community 92 - "translation.py"
Cohesion: 0.10
Nodes (16): _clock(), _days(), _long_phrases(), _lower(), _range(), table(), translate(), _vend() (+8 more)

### Community 93 - "export_retours.py"
Cohesion: 0.23
Nodes (7): export(), main(), principal_faults(), scrub(), _cat(), _diag(), test_retours_deviennent_des_exemples()

### Community 94 - "diagnosis"
Cohesion: 0.23
Nodes (6): _defer(), diagnosis(), diagnosis_answers(), _refine(), _save(), vehicle_request()

### Community 95 - "normalize"
Cohesion: 0.08
Nodes (25): _ar_word(), fix_typos(), _french_like_hits(), _replace_phrases(), to_french(), extract_dtc(), strip_accents(), _any() (+17 more)

### Community 96 - "test_avis_mecanicien.py"
Cohesion: 0.33
Nodes (8): _diag(), _garage_verifie(), _other_wilaya_commune(), _register(), test_autre_piece_export_et_ouverture_a_tous(), test_demande_reponse_et_confidentialite(), test_limites_et_annulation(), _vide()

### Community 97 - "run_diagnosis"
Cohesion: 0.09
Nodes (21): warmup(), get_classifier(), DiagnosisInput, informative_words(), _references(), run_diagnosis(), _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index() (+13 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 101 - "maintenance.py"
Cohesion: 0.12
Nodes (14): MaintenanceRecord, _by_kind(), lines(), summary(), _visit_kind(), add_months(), _concerns(), due_count() (+6 more)

### Community 102 - "test_notes_avis.py"
Cohesion: 0.18
Nodes (23): freshness(), proximity(), rank(), rated(), reliability(), score_shop(), ScoredShop, ShopSignals (+15 more)

### Community 103 - "recommendation.py"
Cohesion: 0.08
Nodes (28): ProductFitment, SearchEvent, ShopEvent, shops_recommend(), family_of(), match(), recommend(), roadside() (+20 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "arabic_content"
Cohesion: 0.08
Nodes (9): arabic_content(), broken_link(), health(), impossible_value(), _invalid(), start_warmup(), unexpected_error(), preimport() (+1 more)

### Community 106 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (5): construire_schema(), ecrire_mpd_sql(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 107 - "test_entretien.py"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 108 - "kaggle_run.py"
Cohesion: 0.20
Nodes (14): cmd_adapter(), cmd_dataset(), cmd_dataset_camembert(), cmd_dataset_discussions(), cmd_dataset_eleve(), cmd_dataset_sons(), cmd_output(), cmd_push() (+6 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "sounds.py"
Cohesion: 0.33
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 113 - "test_equipe_magasin.py"
Cohesion: 0.18
Nodes (12): _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi(), test_l_administrateur_dalil_ne_touche_pas_a_l_equipe() (+4 more)

### Community 114 - "Skill « ajouter-source-donnees »"
Cohesion: 0.25
Nodes (6): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Modèle de données (tables shops, products, faults, knowledge_chunks…)

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "get_settings"
Cohesion: 0.10
Nodes (15): get_settings(), decode_token(), new_otp(), redis_client(), require_role(), dep(), _short_hmac(), _owner() (+7 more)

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "Application Android DALIL (Capacitor)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

### Community 120 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.07
Nodes (39): Module de collecte collect(ctx) -> Iterator[Record], rejouable, Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), RappelConso (Licence Ouverte Etalab), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`), Exemples d'amorçage synthétiques du classifieur (+31 more)

### Community 121 - "security.py"
Cohesion: 0.08
Nodes (14): admin_reset_password(), _backup_hash(), _bare_phone(), ConsoleSms, create_token(), current_user(), current_user_optional(), encrypt_secret() (+6 more)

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
Cohesion: 0.12
Nodes (13): PriceWatch, _bucket(), main(), run(), alert_count(), watch_out(), watches(), current() (+5 more)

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
Cohesion: 0.08
Nodes (22): PartCategory, client_key(), CatalogIndex, resolve_category(), resolve_variants(), _condition(), _car(), _import() (+14 more)

### Community 144 - "Le marché automobile algérien (étude)"
Cohesion: 0.22
Nodes (10): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+2 more)

### Community 145 - "_fill_visit"
Cohesion: 0.31
Nodes (6): _check_past(), _clean(), _fill_visit(), maintenance_done(), MaintenanceIn, _visit_values()

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 147 - "main"
Cohesion: 0.13
Nodes (11): adapter(), exporter(), __init__(), lire(), lire_corpus(), lots_par_longueur(), main(), haut() (+3 more)

### Community 150 - "AnswerIn"
Cohesion: 0.38
Nodes (3): AnswerIn, _clean(), OpinionIn

### Community 151 - "DALIL : modèle conceptuel des données (MCD, Merise)"
Cohesion: 0.29
Nodes (6): 1. Cœur : diagnostic, pièces, véhicules, magasins, 2. Compte client : voitures, carnet, papiers, pleins, sons, revente, dossiers des mécaniciens, 3. Magasin : gérance, équipe, revendication, avis, catalogue, pièces mises de côté, Boucles (cycles) du modèle, DALIL : modèle conceptuel des données (MCD, Merise), Règles de gestion principales

### Community 152 - "test_professeur_eleve.py"
Cohesion: 0.16
Nodes (5): avis(), test_causes_autre_rattrapees_par_nom_exact(), test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(), test_melange_des_classifieurs(), test_reponse_souple_et_accord_des_professeurs()

### Community 153 - "check_opening"
Cohesion: 0.40
Nodes (3): check_opening(), _is_time(), test_horaires_invalides()

### Community 159 - "securite.spec.ts"
Cohesion: 0.33
Nodes (4): RFC-6238, inscrire(), phone(), uniq()

### Community 161 - "Installer DALIL sur un nouveau PC"
Cohesion: 0.33
Nodes (6): Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request

### Community 187 - "Service worker"
Cohesion: 0.40
Nodes (3): CACHEABLE_API, PAGES, SHELL_URLS

## Knowledge Gaps
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances`, `deploy/docker-compose.prod.yml avec Caddy (https)`, `Refus de démarrer avec des réglages de développement` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1543 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `notifications.py` to `services/push.py`, `UserVehicle`, `react`, `Product`, `numpy`, `Voyants et chaîne de diagnostic`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `UserVehicle`, `sqlalchemy_orm`, `Shop`, `vehicle_papers.py`, `llm.py`, `test_catalogue_rapide.py`, `recalls.py`, `maintenance.py`, `recommendation.py`, `arabic_content`, `sounds.py`, `security.py`?**
  _High betweenness centrality (0.194) - this node is a cross-community bridge._
- **Are the 190 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 190 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `locale` be split into smaller, more focused modules?**
  _Cohesion score 0.07607843137254902 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `pathlib` to `Démonstration de soutenance (5 minutes)`, `Installer DALIL sur un nouveau PC`, `re`, `Pipeline de données : traduction et chargement (2)`, `Loading`, `Product`, `sys`, `pathlib`, `Chaîne ML et carnets Kaggle (docs)`, `json`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `security.py`, `Son du moteur et vecteurs (2) (2)`, `Sécurité de DALIL (docs)`, `export_retours.py`, `import_osm.py`, `Suivi du projet (SUIVI.md)`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 85 inferred relationships involving `Shop` (e.g. with `contacted_shops()` and `_fill_visit()`) actually correct?**
  _`Shop` has 85 INFERRED edges - model-reasoned connections that need verification._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07042253521126761 - nodes in this community are weakly interconnected._