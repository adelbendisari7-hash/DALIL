# Graph Report - DALIL  (2026-12-26)

## Corpus Check
- 553 files · ~595,434 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 66 file(s) not represented in the graph (top: .ipynb 21, (none) 12, .jsonl 4)

## Summary
- 4706 nodes · 13584 edges · 196 communities (167 shown, 29 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1248 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3cea2435`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- locale
- account.py
- notify
- maintenance.py
- Pipeline de données : traduction et chargement (2)
- shops.py
- classifier.py
- Pipeline : outils communs
- field_validator
- second_opinion.py
- DenseIndex
- get_settings
- api
- numpy
- telecharger_sons.py
- conftest.py
- Tests de l'API
- Inscription et espace magasin (site)
- pathlib
- auth.py
- docker-compose local
- Chaîne ML et carnets Kaggle (docs)
- verifier_causes.py
- t
- titled.ts
- Maintenance.tsx
- react
- Loading
- Essais hybride et point zéro (résultats)
- api.ts
- relecture_etiquettes.py
- Suivi du projet (SUIVI.md)
- professeur.py
- Source Techniconnexion
- oran_commune
- i18n.ts
- Source L'Argus
- security.py
- diagrammes.mjs
- construire_deck.js
- Règle hors sujet et audits d'Oran (résultats)
- test_son_moteur.py
- test_serie3.py
- t
- Intégration continue (ci.yml)
- KnowledgeChunk
- csv
- test_corrections_audit_3.py
- test_professeur_eleve.py
- app/page.tsx
- sound.py
- Forums et Techniconnexion (résultats)
- test_notifications.py
- re
- pipeline.py
- Écran du son moteur
- Consignes du projet (CLAUDE.md)
- Sécurité de DALIL (docs)
- Génération des carnets Kaggle
- models.py
- occasion/page.tsx
- models.py
- preparer_space.py
- Papers.tsx
- test_corrections_audit_2.py
- Démonstration de soutenance (5 minutes)
- sounds.py
- routers/ratings.py
- Application Android (Capacitor)
- public.py
- Blocage après échecs (FailureLock)
- Shop
- Tests de la chaîne LLM
- test_professeur_eleve.py
- ShopMember
- DALIL : modèle logique des données (MLD)
- sys
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- generer_word.py
- fiche-telephone.spec.ts
- schemas.py
- Essais à Oran (protocole)
- @playwright/test
- llm.py
- media.py
- Plan : référentiel des véhicules et nouveaux jeux de données
- translation.py
- Commandes du projet
- normalize
- unicodedata
- test_pipeline.py
- PartHold
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- UserVehicle
- Installer DALIL sur un nouveau PC
- collections
- recommendation.py
- Lecture d'archives en flux
- get_settings
- json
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
- login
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
- Embedding
- Activité Android
- Clés VAPID
- Loading
- Production : site
- Production : web
- Dossier du mémoire
- middleware.ts
- import_osm.py
- fuel.py
- random
- Production : contrôles de santé
- main
- vehicle_papers.py
- Geocoder
- imports.py
- price_history.py
- today_algiers
- alerts
- En-têtes de sécurité du site
- run_diagnosis
- me_delete
- securite.spec.ts
- security_event
- recalls.py
- production_problems
- train_baseline.py
- FailureLock
- test_catalogue_rapide.py
- Plan : côté magasin
- main_tpu
- test_papiers.py
- import_shops
- Skill « ajouter-source-donnees »
- test_jeu_entrainement.py
- import_obdex.py
- purge_security_data
- totp_code
- _price
- create_token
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
4. `Shop` - 149 edges
5. `get_settings()` - 120 edges
6. `PartCategory` - 106 edges
7. `VehicleVariant` - 86 edges
8. `login()` - 78 edges
9. `UserVehicle` - 77 edges
10. `run_diagnosis()` - 62 edges

## Surprising Connections (you probably didn't know these)
- `A. À corriger d'abord (sécurité des personnes, confiance, blocages)` --references--> `api()`  [INFERRED]
  docs/audit-20261224.md → frontend/lib/api.ts
- `Diagnostic, demandes et retours` --references--> `variant_id()`  [INFERRED]
  docs/memoire/05-MLD-modele-logique.md → backend/tests/test_api.py
- `Pièces et connaissances de diagnostic` --references--> `variant_id()`  [INFERRED]
  docs/memoire/05-MLD-modele-logique.md → backend/tests/test_api.py
- `1. Comptes, géographie, sécurité et notifications` --references--> `OtpCode`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `4. Pièces et connaissances de diagnostic` --references--> `KnowledgeChunk`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py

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

## Communities (196 total, 29 thin omitted)

### Community 0 - "locale"
Cohesion: 0.08
Nodes (44): Booklet, BookletPage(), day(), Visit, History(), Answer, MyRequests(), Req (+36 more)

### Community 1 - "account.py"
Cohesion: 0.09
Nodes (30): _check(), _commit(), contacted_shops(), diagnoses(), fuel_delete(), fuel_list(), maintenance_history(), maintenance_undo() (+22 more)

### Community 2 - "notify"
Cohesion: 0.08
Nodes (15): send(), EndpointIn, Keys, push_config(), push_subscribe(), push_test(), push_unsubscribe(), SubscriptionIn (+7 more)

### Community 3 - "maintenance.py"
Cohesion: 0.10
Nodes (17): MaintenanceRecord, MaintenanceVisit, vehicle_booklet(), visit_out(), _by_kind(), lines(), summary(), _visit_kind() (+9 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.10
Nodes (26): read_jsonl(), sha1(), write_jsonl(), dump(), export_training(), load_source(), summary(), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses) (+18 more)

### Community 5 - "shops.py"
Cohesion: 0.05
Nodes (66): User, admin_import(), admin_refs_import(), _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback() (+58 more)

### Community 6 - "classifier.py"
Cohesion: 0.08
Nodes (19): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, get_classifier(), load_classifier(), load_examples(), OnnxEncoderClassifier, train_baseline() (+11 more)

### Community 7 - "Pipeline : outils communs"
Cohesion: 0.10
Nodes (28): client(), download(), get_json(), Record, collectors(), collect(), Context, SourceSpec (+20 more)

### Community 8 - "field_validator"
Cohesion: 0.07
Nodes (12): check_password(), _clean_name(), MePatch, normalize_plate(), RegisterIn, shop_name(), ShopPatch, VehicleIn (+4 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.06
Nodes (36): export(), main(), principal_faults(), scrub(), Fault, SecondOpinion, AnswerIn, _clean() (+28 more)

### Community 10 - "DenseIndex"
Cohesion: 0.09
Nodes (6): DenseIndex, Hit, HybridIndex, KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 11 - "get_settings"
Cohesion: 0.07
Nodes (22): get_settings(), new_otp(), dep(), get_index(), _owner(), test_catalogue_d_une_fiche_non_validee_cache_au_public(), test_code_fixe_des_tests_seulement_avec_les_sms_de_console(), test_les_exemples_du_modele_s_importent_sans_erreur() (+14 more)

### Community 12 - "api"
Cohesion: 0.05
Nodes (56): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+48 more)

### Community 13 - "numpy"
Cohesion: 0.16
Nodes (11): build_profile(), check_quality(), decode_wav(), features_of(), frames_db(), _mel_filters(), analyse(), clips() (+3 more)

### Community 14 - "telecharger_sons.py"
Cohesion: 0.20
Nodes (13): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+5 more)

### Community 15 - "conftest.py"
Cohesion: 0.07
Nodes (36): Commune, FaultPart, PartReference, _load(), main(), purge_demo(), _recode_old_oran(), run() (+28 more)

### Community 16 - "Tests de l'API"
Cohesion: 0.08
Nodes (23): cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes(), test_magasins_demo_marques() (+15 more)

### Community 17 - "Inscription et espace magasin (site)"
Cohesion: 0.10
Nodes (31): FieldForm(), submit(), cleanOpening(), DEFAULT_OPENING, HoursPicker(), Opening, WEEK, PinMap() (+23 more)

### Community 18 - "pathlib"
Cohesion: 0.08
Nodes (29): base(), build(), is_symptom_text(), is_val(), main(), norm(), seed_rows(), test_texts() (+21 more)

### Community 19 - "auth.py"
Cohesion: 0.17
Nodes (16): change_password(), _issue(), login(), logout(), logout_all(), me_patch(), otp_verify(), register() (+8 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.11
Nodes (43): test_banc_evaluation(), ranked_parts(), run(), Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu) (+35 more)

### Community 22 - "verifier_causes.py"
Cohesion: 0.25
Nodes (10): afficher(), bilan(), enregistrer(), excerpt(), load_ver(), main(), principal_faults(), score() (+2 more)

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

### Community 30 - "relecture_etiquettes.py"
Cohesion: 0.15
Nodes (13): proximity(), _rows(), test_intervalle_wilson(), test_separateur_unicode_dans_un_texte(), test_tirage_stratifie_et_mesure(), labelled(), main(), measure() (+5 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (31): DALIL en ligne (tunnel Cloudflare), Recherche hybride (Qwen3-Embedding + bge-reranker), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique (+23 more)

### Community 32 - "professeur.py"
Cohesion: 0.18
Nodes (11): charger_lignes(), consignes(), installer_llama(), lancer_serveur(), lire_pieces(), main(), passer(), poster() (+3 more)

### Community 33 - "Source Techniconnexion"
Cohesion: 0.08
Nodes (20): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+12 more)

### Community 34 - "oran_commune"
Cohesion: 0.29
Nodes (8): _owner(), test_doublon_probable_signale_a_l_administrateur(), test_fermeture_exceptionnelle_et_reconfirmation(), test_fiche_de_l_equipe_proposee_puis_revendiquee_apres_appel(), test_horaires_invalides(), test_inscription_guidee_par_adresse(), test_recherche_adresse_reservee_aux_comptes(), test_verification_par_appel_refus_avec_motif_puis_correction()

### Community 35 - "i18n.ts"
Cohesion: 0.11
Nodes (16): display, metadata, RootLayout(), viewport, NotFound(), LangProvider(), catalogs, current (+8 more)

### Community 36 - "Source L'Argus"
Cohesion: 0.10
Nodes (22): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+14 more)

### Community 37 - "security.py"
Cohesion: 0.05
Nodes (33): get_db(), make_engine(), MechanicJob, admin_plate_reports(), _date(), _fill(), garage_of(), _job() (+25 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (20): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+12 more)

### Community 39 - "construire_deck.js"
Cohesion: 0.12
Nodes (12): fs, icon(), md, path, pptxgen, RDS, React, ROOT (+4 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "test_son_moteur.py"
Cohesion: 0.13
Nodes (18): VehicleSoundCheck, compare(), features(), _avis(), _ecouter(), _faux_modele(), test_avec_empreinte_de_la_voiture(), test_bruit_seul_suffit_au_diagnostic_et_compte() (+10 more)

### Community 42 - "test_serie3.py"
Cohesion: 0.09
Nodes (32): client_hash(), client_ip(), device_id(), _short_hmac(), _trusted_proxy(), _cat(), _garage(), _owned_shop() (+24 more)

### Community 43 - "t"
Cohesion: 0.08
Nodes (41): Account(), remove(), AccountPage(), CarDash(), CarForm(), report(), save(), Cars() (+33 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "KnowledgeChunk"
Cohesion: 0.11
Nodes (15): KnowledgeChunk, Embedder, test_rechargement_des_referentiels_garde_les_identifiants(), 0. Vue d'ensemble, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours (+7 more)

### Community 46 - "csv"
Cohesion: 0.15
Nodes (19): fetch(), main(), aimechanic(), assign_split(), audioset(), cardiag(), clips_of(), dcase() (+11 more)

### Community 47 - "test_corrections_audit_3.py"
Cohesion: 0.06
Nodes (34): _ar_word(), fix_typos(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), extract_dtc(), strip_accents() (+26 more)

### Community 48 - "test_professeur_eleve.py"
Cohesion: 0.12
Nodes (7): avis(), test_causes_autre_rattrapees_par_nom_exact(), test_chaque_piece_a_une_panne_pour_le_melange(), test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(), test_melange_des_classifieurs(), test_pieces_ajoutees_retrouvees_dans_autre(), test_reponse_souple_et_accord_des_professeurs()

### Community 49 - "app/page.tsx"
Cohesion: 0.10
Nodes (28): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+20 more)

### Community 50 - "sound.py"
Cohesion: 0.20
Nodes (14): utcnow(), VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check(), sound_listen() (+6 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "test_notifications.py"
Cohesion: 0.14
Nodes (16): PushSubscription, _bucket(), run(), ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client() (+8 more)

### Community 53 - "re"
Cohesion: 0.13
Nodes (20): _days(), test_conseil_de_plusieurs_voyants_traduit_en_entier(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm() (+12 more)

### Community 54 - "pipeline.py"
Cohesion: 0.07
Nodes (23): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), non_fault_question() (+15 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.17
Nodes (6): CLAUDE.md : consignes pour Claude Code, Application Android Capacitor, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), Application mobile et PWA (APK sans secret, version commerciale https), Application Android (Capacitor) et PWA, GRAPH_REPORT.md

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.12
Nodes (20): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+12 more)

### Community 58 - "Génération des carnets Kaggle"
Cohesion: 0.11
Nodes (13): eleve(), main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement (+5 more)

### Community 59 - "models.py"
Cohesion: 0.05
Nodes (74): Base, _clear_user(), main(), purge(), run(), _variant(), AdminAction, Brand (+66 more)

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

### Community 64 - "test_corrections_audit_2.py"
Cohesion: 0.10
Nodes (20): _observe_feedback(), client_key(), same_address(), _aware(), _day(), verified_by_shop(), verified_counts(), verified_feedback() (+12 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.15
Nodes (14): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Pas à pas du jour de mise en ligne (+6 more)

### Community 66 - "sounds.py"
Cohesion: 0.33
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 67 - "routers/ratings.py"
Cohesion: 0.09
Nodes (26): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+18 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.10
Nodes (23): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+15 more)

### Community 69 - "public.py"
Cohesion: 0.07
Nodes (32): DtcCode, DtcPart, Wilaya, brands(), categories(), communes(), _defer(), diagnosis() (+24 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.15
Nodes (8): RateLimiter, _Req, test_limite_par_appareil_et_plafond_par_adresse(), test_limite_sms_ne_depend_jamais_de_l_appareil(), test_limite_globale_par_adresse(), test_limiteur_ne_grossit_pas_sans_fin(), test_trop_de_sms_pour_un_meme_numero(), test_limite_d_essais_par_vrai_client_derriere_le_relais()

### Community 71 - "Shop"
Cohesion: 0.06
Nodes (28): Shop, admin_claim(), admin_merge(), admin_plate_report_resolve(), admin_reject(), admin_reset_password(), admin_security(), admin_shops() (+20 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.16
Nodes (16): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+8 more)

### Community 73 - "test_professeur_eleve.py"
Cohesion: 0.15
Nodes (4): blend(), BlendedClassifier, part_proba(), test_melange_par_panne_et_selon_la_longueur()

### Community 74 - "ShopMember"
Cohesion: 0.11
Nodes (15): ShopMember, _member(), _member_out(), MemberIn, MemberPatch, _perms(), team_activity(), team_add() (+7 more)

### Community 75 - "DALIL : modèle logique des données (MLD)"
Cohesion: 0.20
Nodes (9): Comptes, sécurité et notifications, Correspondance MCD -> MLD, DALIL : modèle logique des données (MLD), Diagnostic, demandes et retours, Géographie, Notation, Pièces et connaissances de diagnostic, Règles de passage du MCD au MLD appliquées (+1 more)

### Community 76 - "sys"
Cohesion: 0.18
Nodes (9): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), convert(), _fuzzy(), _slugs(), walk() (+1 more)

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
Cohesion: 0.12
Nodes (24): main(), push_host_ok(), _enable_2fa(), _h(), push_user(), _register(), test_abonnement_aux_notifications_vers_une_adresse_quelconque_refuse(), test_administration_exige_la_double_authentification_si_demandee() (+16 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "generer_word.py"
Cohesion: 0.36
Nodes (4): convertir(), en_ligne(), main(), taille_png()

### Community 85 - "fiche-telephone.spec.ts"
Cohesion: 0.08
Nodes (14): rows, uniq, constats, mesures, report, changed, newest(), SOURCES (+6 more)

### Community 86 - "schemas.py"
Cohesion: 0.12
Nodes (22): AnswersRequest, ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso(), LoginIn, OtpVerify (+14 more)

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.22
Nodes (10): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+2 more)

### Community 88 - "@playwright/test"
Cohesion: 0.08
Nodes (21): inscrire(), Utterance, uniq, DB, inscrire(), uniq, inscrire(), phone() (+13 more)

### Community 89 - "llm.py"
Cohesion: 0.08
Nodes (18): AnthropicProvider, build_user_message(), _CallBudget, clean_explanation(), get_llm(), LLMProvider, OpenAICompatProvider, _parse_json() (+10 more)

### Community 90 - "media.py"
Cohesion: 0.11
Nodes (7): clean_jpeg(), DbStorage, Storage, test_photo_refusee(), test_erreur_imprevue_sans_details_techniques(), Fichiers envoyés (JPEG nettoyés, bombe zip, XXE), Espace magasin (phases 1 à 4, idées A à E)

### Community 91 - "Plan : référentiel des véhicules et nouveaux jeux de données"
Cohesion: 0.11
Nodes (25): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+17 more)

### Community 92 - "translation.py"
Cohesion: 0.09
Nodes (15): _clock(), localize(), _long_phrases(), _lower(), _places(), _range(), table(), translate() (+7 more)

### Community 93 - "Commandes du projet"
Cohesion: 0.19
Nodes (11): Commandes du projet, main(), is_val(), main(), reels(), write(), family_rows(), fault_to_part() (+3 more)

### Community 94 - "normalize"
Cohesion: 0.21
Nodes (5): CatalogIndex, resolve_category(), resolve_variants(), search_categories(), normalize()

### Community 95 - "unicodedata"
Cohesion: 0.16
Nodes (12): _any(), cleared_systems(), danger_kind(), _gap(), _plain(), text_is_dangerous(), _without_benign(), test_danger_alerte() (+4 more)

### Community 96 - "test_pipeline.py"
Cohesion: 0.15
Nodes (19): chunk_rows(), LicenseError, categories_en(), categories_fr(), family_fr(), _match(), _norm(), taxonomy() (+11 more)

### Community 97 - "PartHold"
Cohesion: 0.10
Nodes (18): PartHold, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action(), shop_holds() (+10 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 100 - "UserVehicle"
Cohesion: 0.17
Nodes (16): UserVehicle, VehicleTransfer, _plate(), plate_report(), transfer_accept(), transfer_preview(), TransferAcceptIn, vehicle_label() (+8 more)

### Community 101 - "Installer DALIL sur un nouveau PC"
Cohesion: 0.33
Nodes (6): Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request

### Community 102 - "collections"
Cohesion: 0.13
Nodes (10): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), Ouedkniss : annonces anonymisées, agrégats seulement, deja_vus(), main(), nhtsa() (+2 more)

### Community 103 - "recommendation.py"
Cohesion: 0.09
Nodes (24): shops_recommend(), family_of(), match(), recommend(), roadside(), specialty_names(), verified_stats(), category_lineage() (+16 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "get_settings"
Cohesion: 0.05
Nodes (20): arabic_content(), broken_link(), health(), impossible_value(), _invalid(), security_layer(), start_warmup(), unexpected_error() (+12 more)

### Community 106 - "json"
Cohesion: 0.07
Nodes (19): _load(), seasons(), _generateur(), test_schema_du_memoire_a_jour(), clean_name(), _dump(), main(), norm() (+11 more)

### Community 107 - "test_entretien.py"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 108 - "kaggle_run.py"
Cohesion: 0.26
Nodes (14): cmd_adapter(), cmd_dataset(), cmd_dataset_camembert(), cmd_dataset_discussions(), cmd_dataset_eleve(), cmd_dataset_sons(), cmd_output(), cmd_push() (+6 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "login"
Cohesion: 0.22
Nodes (9): _car(), _d(), _f(), test_hausse_anormale(), test_phrase_de_hausse_comprise_par_le_diagnostic(), test_plein_a_plein_avec_plein_partiel(), test_pleins_non_transmis_a_la_revente(), test_pleins_par_l_api() (+1 more)

### Community 113 - "test_equipe_magasin.py"
Cohesion: 0.18
Nodes (12): _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi(), test_l_administrateur_dalil_ne_touche_pas_a_l_equipe() (+4 more)

### Community 114 - "test_notes_avis.py"
Cohesion: 0.13
Nodes (28): freshness(), rank(), rated(), reliability(), score_shop(), ScoredShop, ShopSignals, _account() (+20 more)

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "login"
Cohesion: 0.16
Nodes (15): login(), test_otp_mauvais_code_et_roles(), test_diagnostic_rattache_a_la_voiture_et_historique(), test_profil_obligatoire_et_facultatif(), test_signalement_puis_liberation_du_matricule(), test_suppression_du_compte_efface_voitures_et_profil(), test_voitures_et_matricule_unique(), _variant() (+7 more)

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "Application Android DALIL (Capacitor)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

### Community 120 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.07
Nodes (39): Module de collecte collect(ctx) -> Iterator[Record], rejouable, Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), RappelConso (Licence Ouverte Etalab), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`), Exemples d'amorçage synthétiques du classifieur (+31 more)

### Community 121 - "auth.py"
Cohesion: 0.13
Nodes (13): OtpCode, me(), otp_request(), totp_setup(), OtpRequest, ConsoleSms, encrypt_secret(), get_sms_sender() (+5 more)

### Community 122 - "pytest"
Cohesion: 0.27
Nodes (10): test_etat_ecrit_librement(), _h(), _register(), test_changer_son_mot_de_passe_et_reinitialisation_par_l_administrateur(), test_compte_supprime_libere_le_numero(), test_empreinte_du_mot_de_passe(), test_inscription_puis_connexion(), test_inscription_refusee() (+2 more)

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

### Community 142 - "import_osm.py"
Cohesion: 0.17
Nodes (11): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), safe_cell() (+3 more)

### Community 143 - "fuel.py"
Cohesion: 0.18
Nodes (13): FuelFill, _fill_fuel(), fuel_add(), fuel_update(), FuelIn, _own_fill(), check_order(), fill_out() (+5 more)

### Community 144 - "random"
Cohesion: 0.14
Nodes (11): assembler(), main(), pannes_des_pieces(), pieces_principales(), build(), explanation(), french_examples(), afficher() (+3 more)

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 147 - "main"
Cohesion: 0.12
Nodes (12): adapter(), bruiter(), exporter(), __init__(), lire(), lire_corpus(), lots_par_longueur(), main() (+4 more)

### Community 148 - "vehicle_papers.py"
Cohesion: 0.19
Nodes (12): VehicleDocument, _fill_paper(), _own_paper(), paper_add(), paper_update(), PaperIn, papers(), alerts() (+4 more)

### Community 150 - "imports.py"
Cohesion: 0.18
Nodes (12): _check_xlsx(), _condition(), _decode(), import_products(), ImportRefused, ImportReport, ImportUnreadable, _product_key() (+4 more)

### Community 151 - "price_history.py"
Cohesion: 0.18
Nodes (9): _aware(), lowest(), _month_ends(), _point(), _points(), _record_prices(), _state(), summary() (+1 more)

### Community 152 - "today_algiers"
Cohesion: 0.18
Nodes (9): today_algiers(), _check_past(), _clean(), _fill_visit(), maintenance_done(), maintenance_visit_update(), MaintenanceIn, _visit_values() (+1 more)

### Community 153 - "alerts"
Cohesion: 0.13
Nodes (10): alerts(), price_watch_add(), price_watch_seen(), PriceWatchIn, TransferIn, alert_count(), watch_out(), watches() (+2 more)

### Community 155 - "run_diagnosis"
Cohesion: 0.08
Nodes (20): _refine(), DiagnosisInput, informative_words(), _references(), run_diagnosis(), _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index(), test_prechargement_sans_erreur() (+12 more)

### Community 158 - "me_delete"
Cohesion: 0.13
Nodes (7): AccountDelete, me_delete(), clear_session_cookie(), current_claims(), decode_token(), _https(), set_session_cookie()

### Community 159 - "securite.spec.ts"
Cohesion: 0.33
Nodes (4): RFC-6238, inscrire(), phone(), uniq()

### Community 160 - "security_event"
Cohesion: 0.17
Nodes (8): _second_factor(), totp_backup_codes(), _backup_hash(), check_totp(), _maybe_alert(), new_backup_codes(), revoke(), security_event()

### Community 161 - "recalls.py"
Cohesion: 0.28
Nodes (10): brand_key(), car_identity(), for_car(), _generation_after(), index(), _index(), norm(), _siblings() (+2 more)

### Community 162 - "production_problems"
Cohesion: 0.22
Nodes (7): production_problems(), Settings, decrypt_secret(), _fernet(), test_cle_de_la_double_authentification_separee(), test_reglages_de_production_exigent_la_securite(), test_reglages_de_production_refuses()

### Community 163 - "train_baseline.py"
Cohesion: 0.21
Nodes (7): fiche_examples(), corpus_examples(), evaluate(), fault_to_part(), main(), relabel(), train_on_set()

### Community 164 - "FailureLock"
Cohesion: 0.19
Nodes (4): FailureLock, redis_client(), test_blocage_par_numero_apres_trop_d_echecs(), test_limiteurs_partages_dans_redis()

### Community 165 - "test_catalogue_rapide.py"
Cohesion: 0.27
Nodes (10): _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien(), test_import_de_500_lignes_sans_erreur(), test_photo_de_la_devanture(), test_photo_du_produit_envoyee_servie_remplacee_supprimee() (+2 more)

### Community 166 - "Plan : côté magasin"
Cohesion: 0.26
Nodes (12): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+4 more)

### Community 167 - "main_tpu"
Cohesion: 0.29
Nodes (5): installer_vllm(), lancer_vllm(), main_tpu(), ProfesseurTPU, tpu_present()

### Community 168 - "test_papiers.py"
Cohesion: 0.42
Nodes (7): _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils(), test_magasins_contactes_et_passage_relie_au_magasin(), test_papier_expire_corrige_puis_supprime(), test_papiers_refus_et_voiture_d_un_autre()

### Community 169 - "import_shops"
Cohesion: 0.20
Nodes (5): parse_specialties(), _first_phone(), _float(), import_shops(), product_template()

### Community 170 - "Skill « ajouter-source-donnees »"
Cohesion: 0.25
Nodes (6): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Modèle de données (tables shops, products, faults, knowledge_chunks…)

### Community 171 - "test_jeu_entrainement.py"
Cohesion: 0.31
Nodes (5): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write()

### Community 172 - "import_obdex.py"
Cohesion: 0.48
Nodes (5): _as_list(), _first(), iter_records(), main(), make_translator()

### Community 173 - "purge_security_data"
Cohesion: 0.40
Nodes (4): main(), loop(), purge_security_data(), test_conservation_du_journal_limitee()

### Community 174 - "totp_code"
Cohesion: 0.50
Nodes (3): totp_code(), totp_match(), test_code_totp_conforme_a_la_norme()

### Community 175 - "_price"
Cohesion: 0.50
Nodes (3): _price(), test_prix_ecrits_comme_au_magasin(), test_prix_illisible_ou_impossible_refuse()

### Community 187 - "Service worker"
Cohesion: 0.40
Nodes (3): CACHEABLE_API, PAGES, SHELL_URLS

## Knowledge Gaps
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `Éléments hors GitHub (modèles, données privées, secrets)`, `Prérequis (Git, Python 3.12, Node.js 22)`, `Une branche par tâche et pull request` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1556 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `security.py` to `maintenance.py`, `numpy`, `fuel.py`, `vehicle_papers.py`, `price_history.py`, `react`, `recalls.py`, `Plan : côté magasin`, `pipeline.py`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `sounds.py`, `Shop`, `llm.py`, `media.py`, `PartHold`, `UserVehicle`, `recommendation.py`, `get_settings`?**
  _High betweenness centrality (0.185) - this node is a cross-community bridge._
- **Are the 190 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 190 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `Éléments hors GitHub (modèles, données privées, secrets)` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `locale` be split into smaller, more focused modules?**
  _Cohesion score 0.07607843137254902 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `Commandes du projet` to `Pipeline de données : traduction et chargement (2)`, `second_opinion.py`, `Loading`, `import_osm.py`, `pathlib`, `Chaîne ML et carnets Kaggle (docs)`, `relecture_etiquettes.py`, `Suivi du projet (SUIVI.md)`, `train_baseline.py`, `security.py`, `re`, `Consignes du projet (CLAUDE.md)`, `Sécurité de DALIL (docs)`, `models.py`, `Démonstration de soutenance (5 minutes)`, `sys`, `Essais à Oran (protocole)`, `Installer DALIL sur un nouveau PC`, `Son du moteur et vecteurs (2) (2)`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 83 inferred relationships involving `Shop` (e.g. with `contacted_shops()` and `_fill_visit()`) actually correct?**
  _`Shop` has 83 INFERRED edges - model-reasoned connections that need verification._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09411764705882353 - nodes in this community are weakly interconnected._