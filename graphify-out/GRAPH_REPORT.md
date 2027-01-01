# Graph Report - DALIL  (2027-01-01)

## Corpus Check
- 561 files · ~606,356 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 69 file(s) not represented in the graph (top: .ipynb 24, (none) 12, .jsonl 4)

## Summary
- 4811 nodes · 13772 edges · 189 communities (154 shown, 35 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1227 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `41f2f862`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- locale
- account.py
- main.py
- test_corrections_audit_2.py
- Pipeline de données : traduction et chargement (2)
- shops.py
- classifier.py
- common.py
- field_validator
- second_opinion.py
- KeywordIndex
- import_osm.py
- t
- re
- telecharger_sons.py
- login
- territoire.ts
- re
- auth.py
- docker-compose local
- Chaîne ML et carnets Kaggle (docs)
- Session
- api.ts
- titled.ts
- Maintenance.tsx
- react
- Loading
- Essais hybride et point zéro (résultats)
- engine_sound.py
- json
- Suivi du projet (SUIVI.md)
- professeur.py
- taxonomy_map.py
- test_corrections_audit_3.py
- i18n.ts
- Source L'Argus
- test_son_moteur.py
- diagrammes.mjs
- construire_deck.js
- Règle hors sujet et audits d'Oran (résultats)
- evaluate.py
- recalls.py
- t
- Intégration continue (ci.yml)
- export_retours.py
- price_watch_add
- test_avis_mecanicien.py
- test_professeur_eleve.py
- app/page.tsx
- sound.py
- Forums et Techniconnexion (résultats)
- services/push.py
- entrainer_sons.py
- pipeline.py
- Écran du son moteur
- Consignes du projet (CLAUDE.md)
- Sécurité de DALIL (docs)
- Étape 7 sur Kaggle : traduction et entraînement
- test_corrections_audit.py
- occasion/page.tsx
- models.py
- preparer_space.py
- test_surete_voyants.py
- Session
- Démonstration de soutenance (5 minutes)
- sounds.py
- routers/ratings.py
- Application Android (Capacitor)
- seed.py
- Blocage après échecs (FailureLock)
- admin.py
- Tests de la chaîne LLM
- test_professeur_eleve.py
- Étape 8 : plan de la chaîne de diagnostic
- get_settings
- VehicleVariant
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- test_bruit_diagnostic.py
- fiche-telephone.spec.ts
- DALIL : modèle conceptuel des données (MCD, Merise)
- Essais à Oran (protocole)
- @playwright/test
- llm.py
- test_catalogue_rapide.py
- Plan : référentiel des véhicules et nouveaux jeux de données
- translation.py
- sys
- imports.py
- pipeline.py
- csv
- PartHold
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- models.py
- KnowledgeChunk
- engine_sound_model.py
- shop_stats.py
- Lecture d'archives en flux
- security.py
- main_tpu
- alerts
- kaggle_run.py
- moteur.js
- today_algiers
- Parcours e2e
- Tests Android
- test_equipe_magasin.py
- test_notes_avis.py
- Sauvegardes chiffrées
- Dependabot
- pathlib
- DALIL : diagrammes de cas d'utilisation (UML)
- DALIL : diagrammes de classes (UML)
- Registre des sources de données (data/SOURCES.md)
- notifications.py
- pytest
- DALIL : modèle physique des données (MPD)
- Audit complet de DALIL (24/12/2026)
- Production : durcissement des conteneurs
- questions_tpu.py
- Icônes Android
- test_entretien.py
- Production : service
- @playwright/test
- DALIL : modèle organisationnel des traitements (MOT, Merise)
- docker-compose de production
- Production : base
- test_concurrence.py
- Activité Android
- Clés VAPID
- Loading
- Production : site
- Production : web
- Dossier du mémoire
- middleware.ts
- hybrid
- fuel.py
- exporter_sons_onnx.py
- shorten_query
- Production : contrôles de santé
- main
- vehicle_papers.py
- Geocoder
- paper_add
- Product
- En-têtes de sécurité du site
- run_diagnosis
- db.py
- securite.spec.ts
- numpy
- techniconnexion.py
- Embedding
- Le marché automobile algérien (étude)
- Relecture des étiquettes largus_forum
- generer_mld_mpd.py
- Durcissement du serveur
- Service worker
- Vérification des sauvegardes
- Évaluation avec LLM

## God Nodes (most connected - your core abstractions)
1. `t()` - 240 edges
2. `User` - 222 edges
3. `api()` - 163 edges
4. `Shop` - 145 edges
5. `get_settings()` - 120 edges
6. `PartCategory` - 103 edges
7. `VehicleVariant` - 81 edges
8. `login()` - 78 edges
9. `UserVehicle` - 76 edges
10. `run_diagnosis()` - 67 edges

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

## Communities (189 total, 35 thin omitted)

### Community 0 - "locale"
Cohesion: 0.11
Nodes (32): Booklet, BookletPage(), day(), Visit, History(), MyRequests(), ByKind, Data (+24 more)

### Community 1 - "account.py"
Cohesion: 0.10
Nodes (31): _check(), _commit(), diagnoses(), fuel_delete(), fuel_list(), maintenance_history(), maintenance_undo(), maintenance_visit_delete() (+23 more)

### Community 2 - "main.py"
Cohesion: 0.10
Nodes (8): arabic_content(), broken_link(), health(), impossible_value(), _invalid(), security_layer(), unexpected_error(), wants_arabic()

### Community 3 - "test_corrections_audit_2.py"
Cohesion: 0.13
Nodes (19): same_address(), _price(), _car(), _import(), _new_shop(), _owner(), test_client_reconnu_par_son_appareil(), test_elements_inconnus_jamais_d_erreur_500() (+11 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.08
Nodes (33): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), dump(), export_training(), LicenseError, load_source() (+25 more)

### Community 5 - "shops.py"
Cohesion: 0.05
Nodes (70): User, _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties(), garages_recommend() (+62 more)

### Community 6 - "classifier.py"
Cohesion: 0.06
Nodes (27): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, fiche_examples(), get_classifier(), load_classifier(), load_examples(), OnnxEncoderClassifier (+19 more)

### Community 7 - "common.py"
Cohesion: 0.12
Nodes (18): download(), Record, collect(), Context, SourceSpec, aggregate(), _band(), collect() (+10 more)

### Community 8 - "field_validator"
Cohesion: 0.06
Nodes (35): AnswersRequest, check_password(), _clean_name(), ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, LoginIn (+27 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.11
Nodes (20): SecondOpinion, AnswerIn, _clean(), opinion_answer(), opinion_ask(), opinion_cancel(), opinion_get(), OpinionIn (+12 more)

### Community 10 - "KeywordIndex"
Cohesion: 0.21
Nodes (3): KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 11 - "import_osm.py"
Cohesion: 0.11
Nodes (19): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), _rows() (+11 more)

### Community 12 - "t"
Cohesion: 0.14
Nodes (25): ago(), Family, Named, Product, Reviews, Shop, ShopPage(), ShopReviews() (+17 more)

### Community 13 - "re"
Cohesion: 0.09
Nodes (25): _norm(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), clean_name() (+17 more)

### Community 14 - "telecharger_sons.py"
Cohesion: 0.20
Nodes (13): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+5 more)

### Community 16 - "login"
Cohesion: 0.06
Nodes (33): cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes(), test_je_ne_sais_pas() (+25 more)

### Community 17 - "territoire.ts"
Cohesion: 0.10
Nodes (28): ShopMap, Hit, Pin, PinMap(), here(), place(), LocationFields(), MapShop (+20 more)

### Community 18 - "re"
Cohesion: 0.07
Nodes (30): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text(), is_val() (+22 more)

### Community 19 - "auth.py"
Cohesion: 0.09
Nodes (35): OtpCode, AccountDelete, change_password(), _issue(), login(), logout(), logout_all(), me() (+27 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.12
Nodes (22): Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), DenseIndex.ensure_reference (vecteurs des fiches recalculés) (+14 more)

### Community 22 - "Session"
Cohesion: 0.11
Nodes (19): MechanicJob, _date(), _fill(), garage_of(), _job(), job_create(), job_delete(), job_get() (+11 more)

### Community 23 - "api.ts"
Cohesion: 0.07
Nodes (47): Login(), go(), submit(), LoginPage(), PasswordInput(), Saved, Cause, DiagnosisFeedback() (+39 more)

### Community 24 - "titled.ts"
Cohesion: 0.07
Nodes (15): generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata (+7 more)

### Community 25 - "Maintenance.tsx"
Cohesion: 0.06
Nodes (50): CarDash(), gauges(), Data, day(), Draft, Fill, FillForm(), save() (+42 more)

### Community 26 - "react"
Cohesion: 0.09
Nodes (50): Answer, Req, Garage, Garages(), GaragesPage(), Offer, Rec, ShopMap (+42 more)

### Community 27 - "Loading"
Cohesion: 0.05
Nodes (69): FieldForm(), submit(), AnswerPrice(), submit(), Claim, errMsg(), Inbox, Shop (+61 more)

### Community 28 - "Essais hybride et point zéro (résultats)"
Cohesion: 0.18
Nodes (37): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+29 more)

### Community 29 - "engine_sound.py"
Cohesion: 0.16
Nodes (10): build_profile(), check_quality(), decode_wav(), features_of(), frames_db(), _mel_filters(), resample(), signal() (+2 more)

### Community 30 - "json"
Cohesion: 0.10
Nodes (21): _generateur(), test_schema_du_memoire_a_jour(), _as_list(), _first(), iter_records(), main(), make_translator(), build() (+13 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (27): DALIL en ligne (tunnel Cloudflare), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique, Fuite de numéros corrigée avant publication (+19 more)

### Community 32 - "professeur.py"
Cohesion: 0.18
Nodes (11): charger_lignes(), consignes(), installer_llama(), lancer_serveur(), lire_pieces(), main(), passer(), poster() (+3 more)

### Community 33 - "taxonomy_map.py"
Cohesion: 0.13
Nodes (23): client(), get_json(), collect_complaints(), collect_recalls(), _fetch(), _vehicle(), categories_en(), categories_fr() (+15 more)

### Community 34 - "test_corrections_audit_3.py"
Cohesion: 0.07
Nodes (28): _ar_word(), _clean_ar(), fix_typos(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), unknown_arabic() (+20 more)

### Community 35 - "i18n.ts"
Cohesion: 0.06
Nodes (40): Account(), remove(), AccountPage(), HistoryItem, Level, Panel, PasswordForm(), save() (+32 more)

### Community 36 - "Source L'Argus"
Cohesion: 0.11
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 37 - "test_son_moteur.py"
Cohesion: 0.19
Nodes (11): compare(), features(), moteur(), _profil(), test_controles_de_qualite(), test_defauts_reperes_et_situes(), test_meme_moteur_reste_normal_meme_plus_fort(), test_modele_general_par_l_api() (+3 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (20): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+12 more)

### Community 39 - "construire_deck.js"
Cohesion: 0.12
Nodes (12): fs, icon(), md, path, pptxgen, RDS, React, ROOT (+4 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "evaluate.py"
Cohesion: 0.38
Nodes (17): Cas de démonstration (demo_cases), Jeu dev synthétique (dev_fr_synthetique), Variante A : TF-IDF + régression logistique, Variante C : recherche + modèle de langage, Variante D : chaîne complète, Premier banc, Hors sujet jugé sur le domaine, Seuil 0,12 (+9 more)

### Community 42 - "recalls.py"
Cohesion: 0.28
Nodes (10): brand_key(), car_identity(), for_car(), _generation_after(), index(), _index(), norm(), _siblings() (+2 more)

### Community 43 - "t"
Cohesion: 0.06
Nodes (54): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+46 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "export_retours.py"
Cohesion: 0.19
Nodes (9): export(), main(), principal_faults(), scrub(), Fault, parts_to_faults(), _cat(), _diag() (+1 more)

### Community 46 - "price_watch_add"
Cohesion: 0.17
Nodes (10): _plate(), plate_report(), price_watch_add(), price_watch_seen(), transfer_accept(), transfer_preview(), TransferAcceptIn, alert_count() (+2 more)

### Community 47 - "test_avis_mecanicien.py"
Cohesion: 0.33
Nodes (8): _diag(), _garage_verifie(), _other_wilaya_commune(), _register(), test_autre_piece_export_et_ouverture_a_tous(), test_demande_reponse_et_confidentialite(), test_limites_et_annulation(), _vide()

### Community 48 - "test_professeur_eleve.py"
Cohesion: 0.08
Nodes (10): sign_weight(), avis(), test_causes_autre_rattrapees_par_nom_exact(), test_chaque_piece_a_une_panne_pour_le_melange(), test_fusion_quand_un_juge_n_avait_pas_la_piece_dans_sa_liste(), test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(), test_melange_des_classifieurs(), test_piece_nommee_pese_moins_dans_un_long_message() (+2 more)

### Community 49 - "app/page.tsx"
Cohesion: 0.11
Nodes (26): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+18 more)

### Community 50 - "sound.py"
Cohesion: 0.19
Nodes (14): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+6 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "services/push.py"
Cohesion: 0.06
Nodes (36): NotificationSent, PushSubscription, _bucket(), main(), run(), send(), push_config(), ConsolePush (+28 more)

### Community 53 - "entrainer_sons.py"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 54 - "pipeline.py"
Cohesion: 0.15
Nodes (10): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), _main() (+2 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.12
Nodes (12): CLAUDE.md : consignes pour Claude Code, Application Android Capacitor, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22) (+4 more)

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.11
Nodes (22): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+14 more)

### Community 58 - "Étape 7 sur Kaggle : traduction et entraînement"
Cohesion: 0.10
Nodes (14): eleve(), main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement (+6 more)

### Community 59 - "test_corrections_audit.py"
Cohesion: 0.08
Nodes (38): ProductFitment, Shop, ShopActivity, ShopBrand, ShopCategory, ShopClaim, ShopMember, _copy_card() (+30 more)

### Community 60 - "occasion/page.tsx"
Cohesion: 0.06
Nodes (38): day(), JobPage(), patch(), remove(), MechanicPage(), NewJob(), save(), Check (+30 more)

### Community 61 - "models.py"
Cohesion: 0.03
Nodes (32): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+24 more)

### Community 62 - "preparer_space.py"
Cohesion: 0.22
Nodes (9): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+1 more)

### Community 63 - "test_surete_voyants.py"
Cohesion: 0.29
Nodes (6): text_is_dangerous(), test_danger_alerte(), test_entretien_pas_dangereux(), test_pas_de_fausse_alerte(), test_systeme_mis_hors_de_cause(), test_voyant_d_huile_dangereux()

### Community 64 - "Session"
Cohesion: 0.10
Nodes (20): brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers(), diagnosis_get(), dtc() (+12 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.28
Nodes (7): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public

### Community 66 - "sounds.py"
Cohesion: 0.33
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 67 - "routers/ratings.py"
Cohesion: 0.06
Nodes (36): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+28 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.10
Nodes (23): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+15 more)

### Community 69 - "seed.py"
Cohesion: 0.08
Nodes (28): Commune, DtcCode, DtcPart, FaultPart, PartReference, Wilaya, _load(), main() (+20 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.08
Nodes (16): client_ip(), device_id(), FailureLock, _https(), RateLimiter, redis_client(), set_session_cookie(), _trusted_proxy() (+8 more)

### Community 71 - "admin.py"
Cohesion: 0.06
Nodes (34): AdminAction, PlateReport, resolve_report(), admin_actions(), admin_claim(), admin_import(), admin_merge(), admin_plate_report_resolve() (+26 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.16
Nodes (16): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+8 more)

### Community 73 - "test_professeur_eleve.py"
Cohesion: 0.08
Nodes (13): blend(), BlendedClassifier, part_proba(), test_melange_garde_l_ancien_modele_pour_la_darija(), test_melange_par_panne_et_selon_la_longueur(), assembler(), main(), pannes_des_pieces() (+5 more)

### Community 74 - "Étape 8 : plan de la chaîne de diagnostic"
Cohesion: 0.22
Nodes (9): Étape 8 : plan de la chaîne de diagnostic, Cache des réponses de diagnostic, Critère de fin : 20 cas démo, hors sujet, aucune référence générée, Indicateur de progression, Recherche hybride (Qwen3-Embedding + bge-reranker), Repli automatique si le modèle de langage ne répond pas, Variante D (chaîne complète + modèle affiné), Défaut : reclassement non chargé au démarrage (corrigé) (+1 more)

### Community 75 - "get_settings"
Cohesion: 0.06
Nodes (24): get_settings(), start_warmup(), warmup(), create_token(), require_role(), dep(), _short_hmac(), Embedder (+16 more)

### Community 76 - "VehicleVariant"
Cohesion: 0.06
Nodes (51): Brand, Model, VehicleVariant, admin_metrics(), seed_vehicles(), admin_headers(), client(), db() (+43 more)

### Community 77 - "Dépendances du site"
Cohesion: 0.10
Nodes (23): devDependencies, @playwright/test@^1.65.1, @types/leaflet@^1.9.22, @types/node@^26.6.6, @types/react@^19.3.0, @types/react-dom@^19.3.0, typescript@^5.9.3, typescript (+15 more)

### Community 78 - "outils.mjs"
Cohesion: 0.17
Nodes (16): classe(), FK_LABEL, ICI, liens(), OPS, SCHEMA, T, table() (+8 more)

### Community 79 - "Cahier des charges"
Cohesion: 0.07
Nodes (29): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Dépendances ML (torch CPU, transformers) pour recherche hybride, Redis facultatif pour limiteurs partagés, fakeredis en test (+21 more)

### Community 80 - "test_securite.py"
Cohesion: 0.05
Nodes (38): main(), production_problems(), Settings, decrypt_secret(), encrypt_secret(), _fernet(), totp_code(), totp_match() (+30 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "test_bruit_diagnostic.py"
Cohesion: 0.39
Nodes (6): _avis(), _ecouter(), _faux_modele(), test_avec_empreinte_de_la_voiture(), test_bruit_seul_suffit_au_diagnostic_et_compte(), test_ecouter_sans_compte()

### Community 85 - "fiche-telephone.spec.ts"
Cohesion: 0.08
Nodes (14): rows, uniq, constats, mesures, report, changed, newest(), SOURCES (+6 more)

### Community 86 - "DALIL : modèle conceptuel des données (MCD, Merise)"
Cohesion: 0.22
Nodes (7): owned_job(), 1. Cœur : diagnostic, pièces, véhicules, magasins, 2. Compte client : voitures, carnet, papiers, pleins, sons, revente, dossiers des mécaniciens, 3. Magasin : gérance, équipe, revendication, avis, catalogue, pièces mises de côté, Boucles (cycles) du modèle, DALIL : modèle conceptuel des données (MCD, Merise), Règles de gestion principales

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.13
Nodes (17): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+9 more)

### Community 88 - "@playwright/test"
Cohesion: 0.08
Nodes (21): inscrire(), Utterance, uniq, DB, inscrire(), uniq, inscrire(), phone() (+13 more)

### Community 89 - "llm.py"
Cohesion: 0.10
Nodes (12): AnthropicProvider, build_user_message(), _CallBudget, clean_explanation(), get_llm(), LLMProvider, OpenAICompatProvider, _parse_json() (+4 more)

### Community 90 - "test_catalogue_rapide.py"
Cohesion: 0.05
Nodes (33): clean_jpeg(), DbStorage, Storage, _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien() (+25 more)

### Community 91 - "Plan : référentiel des véhicules et nouveaux jeux de données"
Cohesion: 0.21
Nodes (14): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+6 more)

### Community 92 - "translation.py"
Cohesion: 0.09
Nodes (17): _clock(), _days(), _long_phrases(), _lower(), _places(), _range(), table(), translate() (+9 more)

### Community 93 - "sys"
Cohesion: 0.10
Nodes (20): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), Commandes du projet, main(), is_val(), main() (+12 more)

### Community 94 - "imports.py"
Cohesion: 0.07
Nodes (29): PartCategory, admin_refs_import(), is_landline(), CatalogIndex, resolve_category(), resolve_variants(), search_categories(), normalize() (+21 more)

### Community 95 - "pipeline.py"
Cohesion: 0.07
Nodes (25): extract_dtc(), strip_accents(), non_fault_question(), _normalized(), _part_view(), _part_words(), _pick_questions(), question_bank() (+17 more)

### Community 96 - "csv"
Cohesion: 0.10
Nodes (26): test_banc_evaluation(), fetch(), main(), OpenStreetMap magasins (ODbL), Données magasins d'Oran (phase A collecte, phase B libre-service, fraîcheur), aimechanic(), assign_split(), audioset() (+18 more)

### Community 97 - "PartHold"
Cohesion: 0.11
Nodes (17): PartHold, hold_cancel(), hold_create(), holds_mine(), shop_hold_action(), shop_holds(), _aware(), cancel() (+9 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 100 - "models.py"
Cohesion: 0.06
Nodes (44): Base, _clear_user(), main(), purge(), run(), _variant(), ContactEvent, DiagnosisSession (+36 more)

### Community 101 - "KnowledgeChunk"
Cohesion: 0.29
Nodes (4): KnowledgeChunk, seed_knowledge(), test_rechargement_des_referentiels_garde_les_identifiants(), test_vecteurs_des_fiches_manquants_recalcules()

### Community 102 - "engine_sound_model.py"
Cohesion: 0.39
Nodes (4): analyse(), available(), clips(), _load()

### Community 103 - "shop_stats.py"
Cohesion: 0.08
Nodes (25): SearchEvent, ShopEvent, shops_recommend(), family_of(), match(), recommend(), roadside(), specialty_names() (+17 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "security.py"
Cohesion: 0.06
Nodes (21): RevokedToken, SecurityEvent, start_daily_loop(), loop(), _bare_phone(), ConsoleSms, current_claims(), current_user_optional() (+13 more)

### Community 106 - "main_tpu"
Cohesion: 0.20
Nodes (8): Expert, main_expert(), installer_vllm(), lancer_vllm(), main_tpu(), ProfesseurTPU, tpu_present(), main_questions()

### Community 107 - "alerts"
Cohesion: 0.40
Nodes (3): alerts(), due_count(), due_items()

### Community 108 - "kaggle_run.py"
Cohesion: 0.23
Nodes (16): cmd_adapter(), cmd_dataset(), cmd_dataset_camembert(), cmd_dataset_discussions(), cmd_dataset_eleve(), cmd_dataset_expert(), cmd_dataset_questions(), cmd_dataset_sons() (+8 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "today_algiers"
Cohesion: 0.17
Nodes (12): _check_past(), _clean(), _fill_fuel(), _fill_visit(), fuel_add(), fuel_update(), FuelIn, maintenance_done() (+4 more)

### Community 113 - "test_equipe_magasin.py"
Cohesion: 0.18
Nodes (12): _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi(), test_l_administrateur_dalil_ne_touche_pas_a_l_equipe() (+4 more)

### Community 114 - "test_notes_avis.py"
Cohesion: 0.12
Nodes (29): freshness(), proximity(), rank(), rated(), reliability(), score_shop(), ScoredShop, ShopSignals (+21 more)

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "pathlib"
Cohesion: 0.07
Nodes (23): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), apprendre(), charger(), choisir(), lire() (+15 more)

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "DALIL : diagrammes de classes (UML)"
Cohesion: 0.25
Nodes (7): 0. Vue d'ensemble, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, DALIL : diagrammes de classes (UML), Régénérer les diagrammes

### Community 120 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.07
Nodes (38): Module de collecte collect(ctx) -> Iterator[Record], rejouable, Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), RappelConso (Licence Ouverte Etalab), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`) (+30 more)

### Community 121 - "notifications.py"
Cohesion: 0.15
Nodes (7): today_algiers(), _by_kind(), lines(), summary(), current(), seasons(), test_saison_du_jour()

### Community 122 - "pytest"
Cohesion: 0.20
Nodes (11): test_etat_ecrit_librement(), test_rang_et_melange(), test_rien_de_personnel_dans_les_taches(), _h(), _register(), test_changer_son_mot_de_passe_et_reinitialisation_par_l_administrateur(), test_compte_supprime_libere_le_numero(), test_inscription_puis_connexion() (+3 more)

### Community 123 - "DALIL : modèle physique des données (MPD)"
Cohesion: 0.25
Nodes (7): 1. Comptes, géographie, sécurité et notifications, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, Choix physiques, DALIL : modèle physique des données (MPD)

### Community 124 - "Audit complet de DALIL (24/12/2026)"
Cohesion: 0.20
Nodes (9): A. À corriger d'abord (sécurité des personnes, confiance, blocages), Audit complet de DALIL (24/12/2026), B. Fonctions qui marchent mal, C. Précision du diagnostic, Ce qui a été contrôlé, D. Arabe, E. Affichage et textes, F. Application Android (+1 more)

### Community 125 - "Production : durcissement des conteneurs"
Cohesion: 0.20
Nodes (10): cap_drop, depends_on, read_only, restart, security_opt, tmpfs, volumes, condition (+2 more)

### Community 126 - "questions_tpu.py"
Cohesion: 0.38
Nodes (3): consignes_questions(), LecteurReponses, verifier_reponses()

### Community 127 - "Icônes Android"
Cohesion: 0.22
Nodes (6): DENSITIES, png(), require, RES, sharp, symbol

### Community 128 - "test_entretien.py"
Cohesion: 0.18
Nodes (17): visit_out(), add_months(), _concerns(), items(), schedule(), _car(), _history(), _plan() (+9 more)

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

### Community 134 - "test_concurrence.py"
Cohesion: 0.40
Nodes (3): _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index(), test_prechargement_sans_erreur()

### Community 137 - "Loading"
Cohesion: 0.10
Nodes (25): Poster(), PosterPage(), Qr(), Shop, PageLoading(), Loading(), day(), Recall (+17 more)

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

### Community 142 - "hybrid"
Cohesion: 0.15
Nodes (8): _diag(), FakeEmbedder, FakeReranker, hybrid(), test_garde_fou_vectoriel_absent_en_mode_mots_cles(), test_garde_fou_vectoriel_du_domaine(), encode_query(), _vec()

### Community 143 - "fuel.py"
Cohesion: 0.12
Nodes (16): check_order(), fill_out(), fills(), rise(), segments(), status(), summary(), _car() (+8 more)

### Community 144 - "exporter_sons_onnx.py"
Cohesion: 0.27
Nodes (5): build(), __init__(), lin(), main(), read()

### Community 145 - "shorten_query"
Cohesion: 0.47
Nodes (3): shorten_query(), test_coupe_a_la_fin_d_un_mot(), test_texte_court_inchange_et_zero_desactive()

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 147 - "main"
Cohesion: 0.11
Nodes (14): adapter(), bruiter(), exporter(), __init__(), passer(), lire(), lire_corpus(), lots_par_longueur() (+6 more)

### Community 148 - "vehicle_papers.py"
Cohesion: 0.23
Nodes (8): papers(), vehicle_booklet(), alerts(), current(), doc_out(), history(), status(), Papiers des voitures (contrôle technique, assurance)

### Community 150 - "paper_add"
Cohesion: 0.83
Nodes (4): _fill_paper(), paper_add(), paper_update(), PaperIn

### Community 151 - "Product"
Cohesion: 0.08
Nodes (29): Feedback, PricePoint, Product, _aware(), lowest(), _month_ends(), _point(), _points() (+21 more)

### Community 155 - "run_diagnosis"
Cohesion: 0.14
Nodes (21): DiagnosisInput, informative_words(), _references(), run_diagnosis(), test_arabe_incompris_message_clair(), test_diagnostic_en_darija(), test_francais_inchange(), test_freins_en_arabe_ne_roulez_pas() (+13 more)

### Community 158 - "db.py"
Cohesion: 0.09
Nodes (14): get_db(), make_engine(), HoldAction, HoldIn, EndpointIn, Keys, push_subscribe(), push_test() (+6 more)

### Community 159 - "securite.spec.ts"
Cohesion: 0.33
Nodes (4): RFC-6238, inscrire(), phone(), uniq()

### Community 161 - "numpy"
Cohesion: 0.11
Nodes (19): ecart(), main(), meler(), normer(), notes(), rang(), check_ids(), check_queries() (+11 more)

### Community 164 - "techniconnexion.py"
Cohesion: 0.08
Nodes (20): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+12 more)

### Community 166 - "Le marché automobile algérien (étude)"
Cohesion: 0.20
Nodes (11): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+3 more)

### Community 171 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (5): construire_schema(), ecrire_mpd_sql(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 187 - "Service worker"
Cohesion: 0.40
Nodes (3): CACHEABLE_API, PAGES, SHELL_URLS

## Knowledge Gaps
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `deploy/docker-compose.prod.yml avec Caddy (https)`, `Refus de démarrer avec des réglages de développement`, `Exemples d'amorçage synthétiques du classifieur` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1602 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `models.py` to `main.py`, `shops.py`, `fuel.py`, `vehicle_papers.py`, `Product`, `react`, `engine_sound.py`, `recalls.py`, `services/push.py`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `sounds.py`, `admin.py`, `llm.py`, `test_catalogue_rapide.py`, `pipeline.py`, `PartHold`, `shop_stats.py`, `security.py`?**
  _High betweenness centrality (0.204) - this node is a cross-community bridge._
- **Are the 186 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 186 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `deploy/docker-compose.prod.yml avec Caddy (https)` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `locale` be split into smaller, more focused modules?**
  _Cohesion score 0.10510510510510511 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `sys` to `Démonstration de soutenance (5 minutes)`, `models.py`, `Pipeline de données : traduction et chargement (2)`, `classifier.py`, `Loading`, `evaluate.py`, `import_osm.py`, `export_retours.py`, `re`, `exporter_sons_onnx.py`, `re`, `auth.py`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `Sécurité de DALIL (docs)`, `Suivi du projet (SUIVI.md)`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10119047619047619 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `locale`, `i18n.ts`, `Loading`, `t`, `app/page.tsx`, `territoire.ts`, `Écran du son moteur`, `api.ts`, `titled.ts`, `Maintenance.tsx`, `react`, `Loading`, `occasion/page.tsx`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._