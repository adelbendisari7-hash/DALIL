# Graph Report - DALIL  (2026-12-05)

## Corpus Check
- 464 files · ~497,281 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3726 nodes · 10411 edges · 168 communities (138 shown, 30 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1014 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Magasins : routeur et catalogue
- Migration 0001 (schéma initial)
- Son du moteur et vecteurs
- Recommandation des magasins
- Inscription et espace magasin (site)
- Administration : signalements et journal
- Hébergement d'essai (Supabase, Space)
- Demandes, garages et dépannage (site)
- Compte client : voitures et signalements
- Pipeline de données : traduction et chargement
- Page Compte du client
- Tests de l'API
- Tableau de bord voiture (entretien, pleins, prix)
- Page d'accueil
- Modèles de données (référentiels)
- Classifieur à deux niveaux
- docker-compose local
- Voyants et chaîne de diagnostic
- Équipe du magasin et pièces mises de côté
- Export des retours
- Équipe du magasin et pièces mises de côté (2)
- Configuration et contrôles de production
- Affiche QR et équipe (site)
- Essais hybride et point zéro (résultats)
- Darija
- Voyants et chaîne de diagnostic (2)
- Véhicules et routes publiques
- Photos (media)
- Base de données et notifications push
- Pipeline : outils communs
- Page de résultat du diagnostic
- Chaîne ML et carnets Kaggle (docs)
- Application FastAPI (main)
- Recherche dense (index de vecteurs)
- Source L'Argus
- Rappels constructeurs
- Relecture des étiquettes
- Règle hors sujet et audits d'Oran (résultats)
- Catalogue et recherche de pièces
- Extraction des causes et Ouedkniss
- Configuration et traduction
- Modèles de données (référentiels) (2)
- Schémas et validation des entrées
- Authentification (connexion, OTP, mots de passe)
- Interface du modèle de langage
- Sons : assemblage et OSM
- Intégration continue (ci.yml)
- Tests entretien
- Cahier des charges
- Source Techniconnexion
- Écran du son moteur
- Suivi du projet (SUIVI.md)
- Vérification des causes
- Forums et Techniconnexion (résultats)
- Démonstration de soutenance
- Schémas et validation des entrées (2)
- Configuration et contrôles de production (2)
- Sources de données et licences
- Sécurité de DALIL (docs)
- Page Compte du client (2)
- Demandes de pièces et réponses
- Abonnements push
- Dépendances du site
- Voitures du client et revente
- Chaîne ML et carnets Kaggle (docs) (2)
- Registre des sources de données
- Papiers de la voiture (site)
- Application Android (Capacitor)
- Sessions de diagnostic et retours
- Produits et comparaison des prix
- Blocage après échecs (FailureLock)
- Tests de la chaîne LLM
- Jeu de test d'Oran
- Jeu d'entraînement commun
- Reclassement par familles (entraînement)
- Production : variables d'environnement
- Configuration TypeScript
- Adresses (Nominatim) et tests d'inscription
- Consignes du projet (CLAUDE.md)
- Captures d'écran (e2e)
- Génération des carnets Kaggle
- Journal de sécurité et administrateurs
- Audit du texte (e2e)
- Plan référentiel et données
- Tableau de bord voiture (entretien, pleins, prix) (2)
- Tests e2e (avis, son, chargement)
- Entraînement du modèle de référence
- Pleins de carburant
- Adresses (Nominatim) et tests d'inscription (2)
- Page de résultat du diagnostic (2)
- Authentification (connexion, OTP, mots de passe) (2)
- Lecture d'archives en flux
- RappelConso et taxonomie
- Entretien des voitures
- Démonstration de soutenance (2)
- Compte client : voitures et signalements (2)
- Papiers de la voiture (service)
- Tests pleins
- Rôles et réglages (dépendances)
- Plan côté magasin
- Parcours e2e
- Tests Android
- Garages et mécaniciens
- Sauvegardes chiffrées
- Étude du marché algérien
- Dependabot
- Journal de sécurité et administrateurs (2)
- Codes OTP et espace magasin
- Bruits au diagnostic
- Adresses (Nominatim) et tests d'inscription (3)
- Voyants et chaîne de diagnostic (3)
- Son du moteur et vecteurs (2)
- Anonymisation Ouedkniss
- Tests e2e de sécurité
- Entraînement des sons
- Skill ajouter-source-donnees
- Construction du référentiel véhicules
- Fiche source L'Argus
- Production : durcissement des conteneurs
- Essais à Oran (protocole)
- Icônes Android
- Journal de sécurité et administrateurs (3)
- Tests papiers
- Production : service
- Démonstration (docs)
- Icônes du site
- Adresses (Nominatim) et tests d'inscription (4)
- docker-compose de production
- Production : base
- Plan de l'étape 8
- Fiche téléphone (e2e)
- Son du moteur et vecteurs (3)
- Activité Android
- Clés VAPID
- Import OBDex
- Production : site
- Production : web
- Test sur téléphone
- Tests e2e du compte
- Journal de sécurité et administrateurs (4)
- Voyants et chaîne de diagnostic (4)
- Production : contrôles de santé
- Installer un nouveau poste
- Scripts du site
- Son du moteur et vecteurs (4)
- En-têtes de sécurité du site
- Relecture L'Argus (résultats)
- Import OpenStreetMap
- Configuration et contrôles de production (3)
- Durcissement du serveur
- Service worker
- Configuration et contrôles de production (4)
- Configuration et contrôles de production (5)
- Vérification des sauvegardes
- Évaluation avec LLM

## God Nodes (most connected - your core abstractions)
1. `User` - 182 edges
2. `t()` - 163 edges
3. `api()` - 128 edges
4. `Shop` - 120 edges
5. `PartCategory` - 86 edges
6. `get_settings()` - 84 edges
7. `login()` - 69 edges
8. `UserVehicle` - 66 edges
9. `VehicleVariant` - 66 edges
10. `run_diagnosis()` - 56 edges

## Surprising Connections (you probably didn't know these)
- `Moteur de recommandation des magasins (5 signaux pondérés)` --implements--> `score_shop()`  [INFERRED]
  docs/cahier-des-charges.md → backend/app/services/recommendation.py
- `Défense contre l'injection de prompt` --references--> `clean_explanation()`  [EXTRACTED]
  docs/securite.md → backend/app/services/diagnosis/llm.py
- `Requêtes sortantes : SSRF, redirection ouverte, désérialisation` --references--> `safeNext()`  [EXTRACTED]
  docs/securite.md → frontend/lib/api.ts
- `check_queries()` --uses--> `Embedder`  [INFERRED]
  ml/load_vectors.py → backend/app/services/diagnosis/embeddings.py
- `boutique()` --indirect_call--> `_n()`  [INFERRED]
  backend/tests/test_pieces_de_cote.py → data/pipeline/sources/mot.py

## Import Cycles
- 3-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/models.py`

## Hyperedges (group relationships)
- **Chaîne LoRA Kaggle → GGUF → llama.cpp** — ml_kaggle_readme_carnet_03_lora_llm, ml_kaggle_readme_carnet_04_fusion_gguf, ml_readme_gguf_q4_k_m, ml_readme_gguf_q8_0, ml_readme_llama_cpp [EXTRACTED 1.00]
- **Jeux d'évaluation du diagnostic** — ml_results_20261117_1533_hybride_int8_10x256_dev_fr_synthetique, ml_results_20261117_1533_hybride_int8_10x256_demo_cases, ml_results_20261118_1756_audit_keyword_audit_ecriture_oran, ml_results_20261118_1801_controle_avant_keyword_audit_ecriture_oran_controle [EXTRACTED 1.00]
- **Quatre variantes de diagnostic comparées (A, B, C, D)** — ml_readme_variante_a_tf_idf_regression_logistique, ml_readme_variante_b_encodeur_multilingue_affine, ml_readme_variante_c_recherche_modele_de_langage, ml_readme_variante_d_chaine_complete [EXTRACTED 1.00]
- **Authentification et sessions sécurisées** — docs_securite_double_authentification, docs_securite_jetons_jwt, docs_securite_cookie_httponly_csrf, docs_securite_blocage_par_numero, backend_app_security [INFERRED 0.85]
- **Comparaison CamemBERT et TF-IDF sur le classifieur à deux niveaux** — ml_results_20261127_0141_camembert_familles_camembert_familles, ml_results_20261127_0332_camembert_pieces_camembert_pieces, ml_results_20261127_0022_forums_techniconnexion_tfidf_lr_fault_reels [INFERRED 0.85]
- **Conformité et sécurité avant la mise en ligne** — docs_plan_mise_en_ligne_loi_18_07, docs_plan_mise_en_ligne_declaration_anpdp, docs_plan_mise_en_ligne_a_faire_avant_d_ouvrir, docs_securite_reste_a_faire, docs_demo_soutenance_purge_demo [INFERRED 0.85]
- **Couverture des 69 wilayas** — data_sources_geo_algerie, data_scripts_build_geo_algerie, backend_app_services_geo, frontend_lib_territoire, docs_suivi_tout_le_territoire [INFERRED 0.85]
- **Progression sur l'écriture d'Oran (audit -> darija -> exemples -> deux niveaux)** — ml_results_20261118_1756_audit_keyword_audit_écriture_d_oran__mots_clés, ml_results_20261118_1805_darija_keyword_normalisation_darija__mots_clés, ml_results_20261118_1817_darija_exemples_keyword_exemples_darija__mots_clés, ml_results_20261124_1205_deux_niveaux_hybride_deux_niveaux_en_hybride [INFERRED 0.85]
- **Progression forums : en service -> V1 -> V2 -> V3 -> V4** — ml_results_20261127_0022_forums_techniconnexion_variante_en_service, ml_results_20261127_0022_forums_techniconnexion_variante_v1_reels_forums, ml_results_20261127_0022_forums_techniconnexion_variante_v2_reels_familles_forums, ml_results_20261127_0111_forums_v3_variante_v3_familles_nettoyees, ml_results_20261127_0132_forums_v4_variante_v4n [INFERRED 0.85]
- **Forums francophones sous accord déclaré, étiquetés par label_quality et anonymisés** — data_sources_largus_forum, data_sources_techniconnexion, data_sources_largus_forum_label_quality, data_sources_largus_forum_anonymisation, data_test_readme_largus_test [INFERRED 0.85]
- **Intégration de L'Argus (relecture, poids, familles)** — ml_results_20261124_0823_largus_famille_largus_forum, ml_results_20261124_0900_relecture_largus_forum_relecture_etiquettes, ml_results_20261124_0900_relecture_largus_forum_quality_weight, ml_results_20261124_1201_deux_niveaux_reglage_classifieur_deux_niveaux, ml_results_20261124_1201_deux_niveaux_reglage_familles_largus_fort_a0_25_20261124 [INFERRED 0.85]
- **Jeux de contrôle jamais vus (règle de mise en service)** — ml_readme_controle_ecriture_oran, ml_readme_controle_largus, ml_readme_controle_techniconnexion, ml_kaggle_readme_regle_mise_en_service [INFERRED 0.85]
- **Jeux de vrais cas privés (L'Argus, Techniconnexion)** — ml_results_20261127_0022_forums_techniconnexion_largus_test, ml_results_20261127_0022_forums_techniconnexion_largus_controle, ml_results_20261127_0022_forums_techniconnexion_techniconnexion_controle [INFERRED 0.85]
- **Protocole d'évaluation séparant entraînement, réglage et mesure** — data_test_readme_oran_test, data_test_readme_dev_fr_synthetique, data_test_readme_largus_test, docs_cahier_des_charges_variantes_experiences, ml_evaluate [INFERRED 0.85]
- **Série exemples réels L'Argus** — ml_results_20261126_1410_exemples_reels_rapport, ml_results_20261126_1412_exemples_reels_et_cas_rapport, ml_results_20261126_1412_exemples_reels_hybride_rapport, ml_results_20261126_1427_exemples_reels_194_hybride_rapport, ml_results_20261126_1531_reglage_alpha_reels_rapport [INFERRED 0.85]
- **Série d'essais de vitesse (actuel, q400, int8, p6, q600)** — ml_results_20261126_1544_vitesse_actuel_rapport, ml_results_20261126_1604_vitesse_400_int8_rapport, ml_results_20261126_1622_vitesse_400_rapport, ml_results_20261126_1638_vitesse_400_p6_rapport, ml_results_20261126_1652_vitesse_600_rapport [INFERRED 0.85]
- **Forums sous accord alimentant les vrais exemples et le classifieur** — data_sources_largus, data_sources_techniconnexion, docs_suivi_vrais_exemples_forums, docs_suivi_classifieur_deux_niveaux, docs_suivi_v3_en_service [INFERRED 0.85]

## Communities (168 total, 30 thin omitted)

### Community 0 - "Magasins : routeur et catalogue"
Cohesion: 0.06
Nodes (53): User, _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties(), garages_recommend() (+45 more)

### Community 1 - "Migration 0001 (schéma initial)"
Cohesion: 0.03
Nodes (29): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+21 more)

### Community 2 - "Son du moteur et vecteurs"
Cohesion: 0.06
Nodes (44): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+36 more)

### Community 3 - "Recommandation des magasins"
Cohesion: 0.06
Nodes (49): PricePoint, SearchEvent, ShopEvent, _aware(), lowest(), _month_ends(), _point(), _points() (+41 more)

### Community 4 - "Inscription et espace magasin (site)"
Cohesion: 0.07
Nodes (63): FieldForm(), submit(), Claim, errMsg(), Inbox, Shop, ShopAdmin(), respond() (+55 more)

### Community 5 - "Administration : signalements et journal"
Cohesion: 0.07
Nodes (35): Shop, ShopClaim, admin_actions(), admin_claim(), admin_import(), admin_merge(), admin_metrics(), admin_plate_report_resolve() (+27 more)

### Community 6 - "Hébergement d'essai (Supabase, Space)"
Cohesion: 0.07
Nodes (34): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+26 more)

### Community 7 - "Demandes, garages et dépannage (site)"
Cohesion: 0.07
Nodes (48): Garage, Garages(), GaragesPage(), ShopMap, Offer, Rec, ShopMap, Shops() (+40 more)

### Community 8 - "Compte client : voitures et signalements"
Cohesion: 0.09
Nodes (42): FuelFill, UserVehicle, _check(), _clean(), _commit(), _fill_fuel(), _fill_paper(), _fill_visit() (+34 more)

### Community 9 - "Pipeline de données : traduction et chargement"
Cohesion: 0.08
Nodes (36): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), dump(), export_training(), LicenseError, load_source() (+28 more)

### Community 10 - "Page Compte du client"
Cohesion: 0.06
Nodes (57): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+49 more)

### Community 11 - "Tests de l'API"
Cohesion: 0.06
Nodes (34): admin_headers(), client(), db(), _db(), login(), cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score() (+26 more)

### Community 12 - "Tableau de bord voiture (entretien, pleins, prix)"
Cohesion: 0.06
Nodes (52): Answer, MyRequests(), Req, ago(), Family, Named, Product, Reviews (+44 more)

### Community 13 - "Page d'accueil"
Cohesion: 0.06
Nodes (41): Due, Home(), submit(), lastSummary(), upkeepWhen(), Family, Hit, PartsPage() (+33 more)

### Community 14 - "Modèles de données (référentiels)"
Cohesion: 0.10
Nodes (26): Brand, DtcCode, DtcPart, Model, PartReference, ShopCategory, VehicleVariant, _load() (+18 more)

### Community 15 - "Classifieur à deux niveaux"
Cohesion: 0.08
Nodes (19): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, get_classifier(), load_classifier(), load_examples(), OnnxEncoderClassifier, train_baseline() (+11 more)

### Community 16 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 17 - "Voyants et chaîne de diagnostic"
Cohesion: 0.09
Nodes (20): get_settings(), production_problems(), Settings, require_role(), dep(), get_embedder(), get_reranker(), _load() (+12 more)

### Community 18 - "Équipe du magasin et pièces mises de côté"
Cohesion: 0.10
Nodes (19): get_db(), PartHold, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action() (+11 more)

### Community 19 - "Export des retours"
Cohesion: 0.07
Nodes (16): Base, make_engine(), export(), principal_faults(), scrub(), AdminAction, Embedding, Fault (+8 more)

### Community 20 - "Équipe du magasin et pièces mises de côté (2)"
Cohesion: 0.10
Nodes (19): ShopMember, _member(), _member_out(), MemberIn, MemberPatch, _perms(), team_activity(), team_add() (+11 more)

### Community 21 - "Configuration et contrôles de production"
Cohesion: 0.08
Nodes (24): _enable_2fa(), _h(), push_user(), _register(), test_alerte_envoyee_aux_administrateurs(), test_ancien_jeton_echange_contre_le_cookie(), test_blocage_par_numero_apres_trop_d_echecs(), test_codes_de_secours_a_usage_unique() (+16 more)

### Community 22 - "Affiche QR et équipe (site)"
Cohesion: 0.08
Nodes (34): Poster(), PosterPage(), Qr(), Shop, PageLoading(), Loading(), day(), Recall (+26 more)

### Community 23 - "Essais hybride et point zéro (résultats)"
Cohesion: 0.18
Nodes (37): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+29 more)

### Community 24 - "Darija"
Cohesion: 0.08
Nodes (22): _ar_word(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), extract_dtc(), normalize(), strip_accents() (+14 more)

### Community 25 - "Voyants et chaîne de diagnostic (2)"
Cohesion: 0.10
Nodes (24): DiagnosisInput, informative_words(), _references(), run_diagnosis(), get_index(), test_arabe_incompris_message_clair(), test_diagnostic_en_darija(), test_francais_inchange() (+16 more)

### Community 26 - "Véhicules et routes publiques"
Cohesion: 0.11
Nodes (22): DiagnosisSession, VehicleRequest, brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers() (+14 more)

### Community 27 - "Photos (media)"
Cohesion: 0.09
Nodes (18): clean_jpeg(), DbStorage, InvalidImage, storage(), Storage, _csv(), jpeg(), _product() (+10 more)

### Community 28 - "Base de données et notifications push"
Cohesion: 0.08
Nodes (20): send(), push_config(), push_subscribe(), push_test(), push_unsubscribe(), SubscriptionIn, _deliver(), deliver_now() (+12 more)

### Community 29 - "Pipeline : outils communs"
Cohesion: 0.13
Nodes (19): client(), download(), get_json(), Record, collectors(), collect(), collect_complaints(), collect_recalls() (+11 more)

### Community 30 - "Page de résultat du diagnostic"
Cohesion: 0.08
Nodes (32): Login(), go(), submit(), LoginPage(), PasswordInput(), Saved, errText(), Saved (+24 more)

### Community 31 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.11
Nodes (23): Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), DenseIndex.ensure_reference (vecteurs des fiches recalculés) (+15 more)

### Community 32 - "Application FastAPI (main)"
Cohesion: 0.08
Nodes (15): arabic_content(), health(), security_layer(), start_warmup(), unexpected_error(), warmup(), _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index() (+7 more)

### Community 33 - "Recherche dense (index de vecteurs)"
Cohesion: 0.09
Nodes (6): DenseIndex, Hit, HybridIndex, KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 34 - "Source L'Argus"
Cohesion: 0.10
Nodes (22): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+14 more)

### Community 35 - "Rappels constructeurs"
Cohesion: 0.11
Nodes (22): KnowledgeChunk, MediaBlob, brand_key(), car_identity(), for_car(), _generation_after(), index(), _index() (+14 more)

### Community 36 - "Relecture des étiquettes"
Cohesion: 0.11
Nodes (19): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), _rows() (+11 more)

### Community 37 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 38 - "Catalogue et recherche de pièces"
Cohesion: 0.11
Nodes (17): ShopBrand, product_import(), parse_specialties(), _check_xlsx(), _first_phone(), _float(), import_products(), import_shops() (+9 more)

### Community 39 - "Extraction des causes et Ouedkniss"
Cohesion: 0.14
Nodes (20): build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), brand_name(), engine_of() (+12 more)

### Community 40 - "Configuration et traduction"
Cohesion: 0.09
Nodes (15): _days(), localize(), _long_phrases(), _lower(), table(), translate(), _vend(), _error_messages() (+7 more)

### Community 41 - "Modèles de données (référentiels) (2)"
Cohesion: 0.11
Nodes (12): Commune, Wilaya, seed_geo(), CommuneFinder, name_key(), place(), wilaya_out(), WilayaFilter (+4 more)

### Community 42 - "Schémas et validation des entrées"
Cohesion: 0.11
Nodes (21): AnswersRequest, check_password(), ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso(), LoginIn (+13 more)

### Community 43 - "Authentification (connexion, OTP, mots de passe)"
Cohesion: 0.17
Nodes (15): change_password(), _issue(), login(), logout(), logout_all(), me_patch(), otp_verify(), register() (+7 more)

### Community 44 - "Interface du modèle de langage"
Cohesion: 0.10
Nodes (12): AnthropicProvider, build_user_message(), _CallBudget, clean_explanation(), get_llm(), LLMProvider, OpenAICompatProvider, _parse_json() (+4 more)

### Community 45 - "Sons : assemblage et OSM"
Cohesion: 0.13
Nodes (21): fetch(), main(), OpenStreetMap magasins (ODbL), Données magasins d'Oran (phase A collecte, phase B libre-service, fraîcheur), aimechanic(), assign_split(), audioset(), cardiag() (+13 more)

### Community 46 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 47 - "Tests entretien"
Cohesion: 0.15
Nodes (19): maintenance_history(), visit_out(), add_months(), due_count(), due_items(), items(), schedule(), _car() (+11 more)

### Community 48 - "Cahier des charges"
Cohesion: 0.09
Nodes (22): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Dépendances ML (torch CPU, transformers) pour recherche hybride, Redis facultatif pour limiteurs partagés, fakeredis en test, Cahier des charges DALIL, Acteurs et parcours (automobiliste, mécanicien, magasin, administrateur), API REST /api/v1, Architecture : une API, trois moteurs, une base PostgreSQL/PostGIS/pgvector, Chaîne de diagnostic (normalisation, recherche, classification, synthèse) (+14 more)

### Community 49 - "Source Techniconnexion"
Cohesion: 0.11
Nodes (14): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+6 more)

### Community 50 - "Écran du son moteur"
Cohesion: 0.12
Nodes (23): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+15 more)

### Community 51 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.10
Nodes (23): Forum L'Argus pannes (accord déclaré), Ouedkniss : annonces anonymisées, agrégats seulement, Voyants du tableau de bord -> pannes types (warning_lights.json), Données sensibles (HTTPS, no-store, service worker, loi 18-07), Suivi du projet DALIL (docs/SUIVI.md), Audit du texte de tout le site (surcharge cognitive), CamemBERT (892 vrais exemples) non retenu, Classifieur à deux niveaux (familles L'Argus, alpha 0,25) (+15 more)

### Community 52 - "Vérification des causes"
Cohesion: 0.16
Nodes (15): build(), explanation(), french_examples(), load_cases(), main(), afficher(), bilan(), enregistrer() (+7 more)

### Community 53 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 54 - "Démonstration de soutenance"
Cohesion: 0.14
Nodes (14): _clear_user(), main(), purge(), run(), _variant(), MaintenanceRecord, MaintenanceVisit, PriceWatch (+6 more)

### Community 55 - "Schémas et validation des entrées (2)"
Cohesion: 0.11
Nodes (8): _clean_name(), MePatch, normalize_plate(), ShopPatch, VehicleIn, check_specialties(), check_opening(), test_matricule_normalise()

### Community 56 - "Configuration et contrôles de production (2)"
Cohesion: 0.10
Nodes (11): _backup_hash(), check_totp(), create_token(), decrypt_secret(), encrypt_secret(), _fernet(), hash_code(), new_backup_codes() (+3 more)

### Community 57 - "Sources de données et licences"
Cohesion: 0.11
Nodes (24): Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), Exemples d'amorçage synthétiques du classifieur, Fiches de pannes DALIL (seed/faults.json), Lexique darija -> français (+16 more)

### Community 58 - "Sécurité de DALIL (docs)"
Cohesion: 0.12
Nodes (21): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+13 more)

### Community 59 - "Page Compte du client (2)"
Cohesion: 0.11
Nodes (17): display, metadata, viewport, LogoMark(), ICONS, TopBar(), Rec, VoiceInput() (+9 more)

### Community 60 - "Demandes de pièces et réponses"
Cohesion: 0.17
Nodes (20): PartCategory, PartRequest, RequestResponse, contacted_shops(), part_request_create(), part_request_respond(), _cat(), _owned_shop() (+12 more)

### Community 61 - "Abonnements push"
Cohesion: 0.16
Nodes (15): PushSubscription, ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client(), test_envoi_reel_abonnement_perime_supprime(), test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client() (+7 more)

### Community 62 - "Dépendances du site"
Cohesion: 0.10
Nodes (24): dependencies, leaflet@^1.9.4, next@^15.5.29, qrcode-generator@2.0.4, react@^19.3.1, react-dom@^19.3.1, devDependencies, @playwright/test@^1.65.1 (+16 more)

### Community 63 - "Voitures du client et revente"
Cohesion: 0.16
Nodes (15): VehicleTransfer, _plate(), transfer_accept(), _transfer_out(), transfer_preview(), transfer_status(), TransferAcceptIn, accept() (+7 more)

### Community 64 - "Chaîne ML et carnets Kaggle (docs) (2)"
Cohesion: 0.29
Nodes (20): test_banc_evaluation(), ranked_parts(), run(), Cas de démonstration (demo_cases), Jeu dev synthétique (dev_fr_synthetique), Variante A : TF-IDF + régression logistique, Variante C : recherche + modèle de langage, Variante D : chaîne complète (+12 more)

### Community 65 - "Registre des sources de données"
Cohesion: 0.14
Nodes (14): Context, SourceSpec, aggregate(), _band(), collect(), _n(), _pct(), rfr_categories() (+6 more)

### Community 66 - "Papiers de la voiture (site)"
Cohesion: 0.14
Nodes (21): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+13 more)

### Community 67 - "Application Android (Capacitor)"
Cohesion: 0.11
Nodes (21): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+13 more)

### Community 68 - "Sessions de diagnostic et retours"
Cohesion: 0.19
Nodes (13): ContactEvent, Feedback, _aware(), reviews(), verified_feedback(), _shop(), test_avis_ancien_contact_sans_empreinte_par_le_diagnostic(), test_avis_contact_trop_ancien_ou_autre_client() (+5 more)

### Community 69 - "Produits et comparaison des prix"
Cohesion: 0.15
Nodes (12): Product, ProductFitment, test_magasin_non_valide_ne_compte_pas(), _cat(), _shop(), test_les_plus_pres_d_abord_ou_le_moins_cher(), test_meilleure_offre_compatible_d_abord(), test_neuf_ou_occasion() (+4 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.14
Nodes (4): FailureLock, RateLimiter, redis_client(), test_limite_d_essais_par_vrai_client_derriere_le_relais()

### Community 71 - "Tests de la chaîne LLM"
Cohesion: 0.17
Nodes (15): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+7 more)

### Community 72 - "Jeu de test d'Oran"
Cohesion: 0.14
Nodes (11): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), export(), convert(), _fuzzy(), main() (+3 more)

### Community 73 - "Jeu d'entraînement commun"
Cohesion: 0.16
Nodes (12): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text(), is_val() (+4 more)

### Community 74 - "Reclassement par familles (entraînement)"
Cohesion: 0.19
Nodes (11): main(), main(), is_val(), main(), reels(), write(), family_rows(), fault_to_part() (+3 more)

### Community 75 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 76 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 77 - "Adresses (Nominatim) et tests d'inscription"
Cohesion: 0.18
Nodes (12): _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi(), test_l_administrateur_dalil_ne_touche_pas_a_l_equipe() (+4 more)

### Community 78 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.11
Nodes (10): CLAUDE.md (consignes DALIL pour Claude Code), Application Android Capacitor (mobile/), Carte du code, DALIL en ligne depuis le PC (tunnel Cloudflare, DALIL-EN-LIGNE.bat), Magasins de démonstration fictifs (is_demo), Application mobile et PWA (APK sans secret, version commerciale https), Étape 11 : essais à Oran (terrain reporté), Graphe des documents (94 documents) (+2 more)

### Community 79 - "Captures d'écran (e2e)"
Cohesion: 0.12
Nodes (10): inscrire(), changed, newest(), SOURCES, stamp, ANDROID, env, out (+2 more)

### Community 80 - "Génération des carnets Kaggle"
Cohesion: 0.16
Nodes (12): main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement, GPU T4 gratuit de Kaggle (+4 more)

### Community 81 - "Journal de sécurité et administrateurs"
Cohesion: 0.15
Nodes (9): main(), SecurityEvent, current_user_optional(), log_admin(), _maybe_alert(), normalize_phone(), revoke(), security_event() (+1 more)

### Community 82 - "Audit du texte (e2e)"
Cohesion: 0.20
Nodes (8): rows, uniq, ADMIN_PHONE, communeOran(), makeCatalog(), OTP, sessionToken(), VENV

### Community 83 - "Plan référentiel et données"
Cohesion: 0.21
Nodes (14): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+6 more)

### Community 84 - "Tableau de bord voiture (entretien, pleins, prix) (2)"
Cohesion: 0.19
Nodes (15): ContactedShop, da(), day(), Draft, History, Item, km(), Maintenance() (+7 more)

### Community 85 - "Tests e2e (avis, son, chargement)"
Cohesion: 0.14
Nodes (4): uniq, PY_PATH, WEB_ENV, @playwright/test

### Community 86 - "Entraînement du modèle de référence"
Cohesion: 0.21
Nodes (7): fiche_examples(), corpus_examples(), evaluate(), fault_to_part(), main(), relabel(), train_on_set()

### Community 87 - "Pleins de carburant"
Cohesion: 0.24
Nodes (7): check_order(), fill_out(), fills(), rise(), segments(), status(), summary()

### Community 88 - "Adresses (Nominatim) et tests d'inscription (2)"
Cohesion: 0.20
Nodes (11): oran_commune(), _owner(), test_doublon_probable_signale_a_l_administrateur(), test_fermeture_exceptionnelle_et_reconfirmation(), test_fiche_de_l_equipe_proposee_puis_revendiquee_apres_appel(), test_horaires_invalides(), test_inscription_guidee_par_adresse(), test_recherche_adresse_reservee_aux_comptes() (+3 more)

### Community 89 - "Page de résultat du diagnostic (2)"
Cohesion: 0.16
Nodes (14): Cause, DiagnosticResult(), answer(), Family, Part, PartLabel(), Question, Ref (+6 more)

### Community 90 - "Authentification (connexion, OTP, mots de passe) (2)"
Cohesion: 0.16
Nodes (7): OtpCode, me(), me_delete(), otp_request(), _role_for(), OtpRequest, password_without_phone()

### Community 91 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 92 - "RappelConso et taxonomie"
Cohesion: 0.27
Nodes (9): collect(), categories_fr(), family_fr(), _match(), _norm(), primary_part_to_fault(), taxonomy(), test_correspondance_francais() (+1 more)

### Community 93 - "Entretien des voitures"
Cohesion: 0.24
Nodes (7): _bucket(), main(), run(), start_daily_loop(), loop(), vehicle_label(), purge_security_data()

### Community 94 - "Démonstration de soutenance (2)"
Cohesion: 0.21
Nodes (8): alerts(), price_watch_add(), PriceWatchIn, alert_count(), watch_out(), watches(), Démonstration de soutenance rejouable (app.demo_soutenance), Troisième série (photo de demande, prix suivis, rappels, mécaniciens, carnet transmis)

### Community 95 - "Compte client : voitures et signalements (2)"
Cohesion: 0.15
Nodes (6): diagnoses(), fuel_list(), price_watches(), vehicle_expenses(), vehicle_maintenance(), vehicle_recalls()

### Community 96 - "Papiers de la voiture (service)"
Cohesion: 0.29
Nodes (6): papers(), alerts(), current(), doc_out(), history(), status()

### Community 97 - "Tests pleins"
Cohesion: 0.22
Nodes (9): _car(), _d(), _f(), test_hausse_anormale(), test_phrase_de_hausse_comprise_par_le_diagnostic(), test_plein_a_plein_avec_plein_partiel(), test_pleins_non_transmis_a_la_revente(), test_pleins_par_l_api() (+1 more)

### Community 98 - "Rôles et réglages (dépendances)"
Cohesion: 0.21
Nodes (5): FakeEmbedder, FakeReranker, hybrid(), encode_query(), _vec()

### Community 99 - "Plan côté magasin"
Cohesion: 0.26
Nodes (12): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+4 more)

### Community 102 - "Garages et mécaniciens"
Cohesion: 0.27
Nodes (7): family_of(), match(), recommend(), roadside(), specialty_names(), _garage(), test_garages_classes_par_specialite_et_proximite()

### Community 103 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 104 - "Étude du marché algérien"
Cohesion: 0.20
Nodes (11): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+3 more)

### Community 105 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 106 - "Journal de sécurité et administrateurs (2)"
Cohesion: 0.20
Nodes (5): clear_session_cookie(), current_claims(), decode_token(), _https(), set_session_cookie()

### Community 107 - "Codes OTP et espace magasin"
Cohesion: 0.24
Nodes (6): new_otp(), _owner(), test_catalogue_d_une_fiche_non_validee_cache_au_public(), test_code_fixe_des_tests_seulement_avec_les_sms_de_console(), test_les_exemples_du_modele_s_importent_sans_erreur(), test_mode_console_annonce_sans_donner_le_code()

### Community 108 - "Bruits au diagnostic"
Cohesion: 0.33
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 109 - "Adresses (Nominatim) et tests d'inscription (3)"
Cohesion: 0.36
Nodes (8): _h(), _register(), test_changer_son_mot_de_passe_et_reinitialisation_par_l_administrateur(), test_compte_supprime_libere_le_numero(), test_inscription_puis_connexion(), test_inscription_refusee(), test_matricule_unique_dans_la_base_et_entre_ses_propres_voitures(), test_numero_unique_quel_que_soit_son_ecriture()

### Community 111 - "Son du moteur et vecteurs (2)"
Cohesion: 0.24
Nodes (6): Commandes du projet (tests, migrations, seed, ML, e2e), build(), __init__(), lin(), main(), read()

### Community 112 - "Anonymisation Ouedkniss"
Cohesion: 0.29
Nodes (4): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub()

### Community 113 - "Tests e2e de sécurité"
Cohesion: 0.25
Nodes (7): RFC-6238, choisirCommune(), inscrire(), phone(), uniq(), inscrireAvecVoiture(), uniq()

### Community 114 - "Entraînement des sons"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 115 - "Skill ajouter-source-donnees"
Cohesion: 0.22
Nodes (7): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Module de collecte collect(ctx) -> Iterator[Record], rejouable, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Modèle de données (tables shops, products, faults, knowledge_chunks…)

### Community 116 - "Construction du référentiel véhicules"
Cohesion: 0.29
Nodes (5): clean_name(), _dump(), main(), norm(), variants_for()

### Community 117 - "Fiche source L'Argus"
Cohesion: 0.24
Nodes (10): Fiche source Forum L'Argus (accord déclaré, français), Anonymisation des forums (auteurs, e-mails, liens, téléphones), Niveaux de confiance d'étiquette label_quality (solution, auteur, reponses, question), Forum Techniconnexion (accord déclaré, robots.txt ai-train=no), Réduction du bruit (citations blockquote, mentions du forum, clôtures de modérateurs), Jeux de test (data/test), Audit d'écriture d'Oran (darija, SMS) et son contrôle, 20 cas de démonstration (critère de l'étape 8) (+2 more)

### Community 118 - "Production : durcissement des conteneurs"
Cohesion: 0.20
Nodes (10): cap_drop, depends_on, read_only, restart, security_opt, tmpfs, volumes, condition (+2 more)

### Community 119 - "Essais à Oran (protocole)"
Cohesion: 0.22
Nodes (10): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+2 more)

### Community 120 - "Icônes Android"
Cohesion: 0.22
Nodes (6): DENSITIES, png(), require, RES, sharp, symbol

### Community 121 - "Journal de sécurité et administrateurs (3)"
Cohesion: 0.31
Nodes (6): client_hash(), client_ip(), _trusted_proxy(), test_adresse_du_client_derriere_le_frontal(), _ip(), test_adresse_transmise_par_le_site_avec_la_cle_partagee()

### Community 122 - "Tests papiers"
Cohesion: 0.42
Nodes (7): _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils(), test_magasins_contactes_et_passage_relie_au_magasin(), test_papier_expire_corrige_puis_supprime(), test_papiers_refus_et_voiture_d_un_autre()

### Community 123 - "Production : service"
Cohesion: 0.22
Nodes (9): build, environment, restart, security_opt, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+1 more)

### Community 124 - "Démonstration (docs)"
Cohesion: 0.28
Nodes (7): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public

### Community 125 - "Icônes du site"
Cohesion: 0.22
Nodes (4): favicons, out, PUB, symbolInner

### Community 127 - "docker-compose de production"
Cohesion: 0.25
Nodes (7): services, volumes, cache, caddy_config, caddy_data, pgdata, uploads

### Community 128 - "Production : base"
Cohesion: 0.25
Nodes (8): depends_on, environment, image, ports, restart, volumes, DALIL_DOMAIN, caddy

### Community 129 - "Plan de l'étape 8"
Cohesion: 0.29
Nodes (7): Étape 8 : plan de la chaîne de diagnostic, Cache des réponses de diagnostic, Indicateur de progression, Recherche hybride (Qwen3-Embedding + bge-reranker), Repli automatique si le modèle de langage ne répond pas, Variante D (chaîne complète + modèle affiné), Recherche hybride (vecteurs + reclassement int8)

### Community 130 - "Fiche téléphone (e2e)"
Cohesion: 0.25
Nodes (3): constats, mesures, report

### Community 131 - "Son du moteur et vecteurs (3)"
Cohesion: 0.43
Nodes (5): check_ids(), check_queries(), fill_db(), install(), main()

### Community 134 - "Import OBDex"
Cohesion: 0.48
Nodes (5): _as_list(), _first(), iter_records(), main(), make_translator()

### Community 135 - "Production : site"
Cohesion: 0.33
Nodes (7): build, DALIL_API_INTERNAL, NEXT_PUBLIC_API_URL, WITH_ML, args, context, build

### Community 136 - "Production : web"
Cohesion: 0.29
Nodes (7): web, cap_drop, depends_on, read_only, restart, security_opt, tmpfs

### Community 137 - "Test sur téléphone"
Cohesion: 0.33
Nodes (7): Pas à pas du jour de mise en ligne, Étape 9 : vérification sur un vrai téléphone, Parcours à cocher (automobiliste, mécanicien, magasin), Réglage Chrome pour dictée et installation en http, Résultats des vérifications (3G, 360 px), Vérification automatique « comme un téléphone », Version de production du site (2,8 s au lieu de 17 s en 3G)

### Community 138 - "Tests e2e du compte"
Cohesion: 0.33
Nodes (3): inscrire(), phone(), uniq()

### Community 139 - "Journal de sécurité et administrateurs (4)"
Cohesion: 0.40
Nodes (3): ConsoleSms, get_sms_sender(), SmsSender

### Community 140 - "Voyants et chaîne de diagnostic (4)"
Cohesion: 0.47
Nodes (3): shorten_query(), test_coupe_a_la_fin_d_un_mot(), test_texte_court_inchange_et_zero_desactive()

### Community 141 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 142 - "Installer un nouveau poste"
Cohesion: 0.33
Nodes (6): Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request

### Community 143 - "Scripts du site"
Cohesion: 0.33
Nodes (6): scripts, build, dev, start, test:e2e, typecheck

## Knowledge Gaps
- **56 isolated node(s):** `DEBIAN_FRONTEND`, `Consentement et codes anonymes (loi 18-07)`, `Essai des automobilistes`, `Essai chronométré des magasins`, `Modèle de compte rendu des essais` (+51 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1170 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `Consignes du projet (CLAUDE.md)` to `Papiers de la voiture (service)`, `Son du moteur et vecteurs`, `Recommandation des magasins`, `Rappels constructeurs`, `Administration : signalements et journal`, `Garages et mécaniciens`, `Demandes, garages et dépannage (site)`, `Bruits au diagnostic`, `Équipe du magasin et pièces mises de côté`, `Équipe du magasin et pièces mises de côté (2)`, `Configuration et contrôles de production (2)`, `Darija`, `Photos (media)`, `Base de données et notifications push`, `Entretien des voitures`, `Démonstration de soutenance (2)`, `Voitures du client et revente`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Are the 155 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 155 INFERRED edges - model-reasoned connections that need verification._
- **What connects `DEBIAN_FRONTEND`, `Consentement et codes anonymes (loi 18-07)`, `Essai des automobilistes` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Magasins : routeur et catalogue` be split into smaller, more focused modules?**
  _Cohesion score 0.058672276764843385 - nodes in this community are weakly interconnected._
- **Why does `react` connect `Demandes, garages et dépannage (site)` to `Papiers de la voiture (site)`, `Inscription et espace magasin (site)`, `Page Compte du client`, `Tableau de bord voiture (entretien, pleins, prix)`, `Page d'accueil`, `Écran du son moteur`, `Tableau de bord voiture (entretien, pleins, prix) (2)`, `Affiche QR et équipe (site)`, `Dépendances du site`, `Page de résultat du diagnostic (2)`, `Page Compte du client (2)`, `Page de résultat du diagnostic`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `Migration 0001 (schéma initial)` be split into smaller, more focused modules?**
  _Cohesion score 0.030303030303030304 - nodes in this community are weakly interconnected._
- **Why does `Tout le territoire : 69 wilayas (partie 1 faite)` connect `Extraction des causes et Ouedkniss` to `Modèles de données (référentiels) (2)`, `Suivi du projet (SUIVI.md)`, `Demandes, garages et dépannage (site)`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._