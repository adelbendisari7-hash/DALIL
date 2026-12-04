# Graph Report - DALIL  (2026-12-04)

## Corpus Check
- 456 files · ~467,331 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3645 nodes · 10501 edges · 187 communities (139 shown, 48 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 996 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Magasins : routeur et catalogue
- Équipe du magasin et pièces mises de côté
- Son du moteur et vecteurs
- Voyants et chaîne de diagnostic
- Configuration et contrôles de production
- Page Compte du client
- Compte client : voitures et signalements
- Schémas et validation des entrées
- Tableau de bord voiture (entretien, pleins, prix)
- Authentification (connexion, OTP, mots de passe)
- Journal de sécurité et administrateurs
- Adresses (Nominatim) et tests d'inscription
- Demandes, garages et dépannage (site)
- Classifieur à deux niveaux
- Composants d'action du site
- Chaîne ML et carnets Kaggle (docs)
- docker-compose local
- Base de données et notifications push
- Administration : signalements et journal
- Pipeline de données : traduction et chargement
- Modèles de données (référentiels)
- Inscription et espace magasin (site)
- Essais hybride et point zéro (résultats)
- Tests de l'API
- Application FastAPI (main)
- Photos (media)
- Hébergement d'essai (Supabase, Space)
- Page de résultat du diagnostic
- Configuration et traduction
- Recherche dense (index de vecteurs)
- Photos en base et variantes de véhicules
- Véhicules et routes publiques
- Source L'Argus
- Règle hors sujet et audits d'Oran (résultats)
- Rôles et réglages (dépendances)
- Source Techniconnexion
- Suivi du projet (SUIVI.md)
- Fiche d'un magasin (site)
- Entraînement du modèle de référence
- Pipeline : outils communs
- Page d'administration
- Affiche QR et équipe (site)
- Page d'accueil
- Intégration continue (ci.yml)
- Statistiques du magasin
- Recommandation des magasins
- Sessions de diagnostic et retours
- Contrôle sonore du véhicule
- Sons : assemblage et OSM
- Forums et Techniconnexion (résultats)
- Démonstration de soutenance
- Abonnements push
- Blocage après échecs (FailureLock)
- Interface du modèle de langage
- Registre des sources de données
- Écran du son moteur
- Catalogue et recherche de pièces
- Dépendances du site
- Demandes de pièces et réponses
- Historique des prix
- Darija
- Import OpenStreetMap
- Voitures du client et revente
- Cahier des charges
- Sources de données et licences
- Papiers de la voiture (site)
- Application Android (Capacitor)
- Reclassement par familles (entraînement)
- Rappels constructeurs
- Extraction des causes et Ouedkniss
- Tests de la chaîne LLM
- Pipeline de données (cœur)
- Téléchargement des sons
- Pleins de carburant
- Jeu d'entraînement commun
- Sécurité de DALIL (docs)
- Recherche de pièces (site)
- Migration 0001 (schéma initial)
- Relecture des étiquettes
- Production : variables d'environnement
- Configuration TypeScript
- Génération des carnets Kaggle
- Jeu de test d'Oran
- Inscription des magasins (horaires)
- Plan référentiel et données
- Entretien des voitures
- Audit du texte (e2e)
- Vérification des causes
- Produits et comparaison des prix
- Garages et mécaniciens
- Consignes du projet (CLAUDE.md)
- Tests e2e (avis, son, chargement)
- Export des retours
- Compte : papiers et passages
- Lecture d'archives en flux
- RappelConso et taxonomie
- Sauvegardes chiffrées
- Étude du marché algérien
- Captures d'écran (e2e)
- Tests entretien
- Tests pleins
- Parcours e2e
- Banc d'évaluation
- Tests Android
- Papiers de la voiture (service)
- Référentiel véhicules (tests)
- Essais à Oran (protocole)
- Plan côté magasin
- Dependabot
- Migrations Alembic (env)
- Dépenses et passages au garage
- Import des références
- Codes OTP et espace magasin
- Bruits au diagnostic
- Anonymisation Ouedkniss
- Entraînement des sons
- Skill ajouter-source-donnees
- Construction du référentiel véhicules
- Production : durcissement des conteneurs
- Démonstration (docs)
- Plan de l'étape 8
- Icônes Android
- Règles de sûreté
- Tests papiers
- Production : service
- Icônes du site
- docker-compose de production
- Production : base
- Fiche téléphone (e2e)
- Construction de l'APK
- Activité Android
- Clés VAPID
- Import OBDex
- Jeux de test (docs)
- Production : site
- Production : web
- Tests e2e de sécurité
- Tests e2e du compte
- Production : contrôles de santé
- Installer un nouveau poste
- Test sur téléphone
- Middleware du site (CSP)
- Scripts du site
- Fiche source L'Argus
- Application Android (docs)
- En-têtes de sécurité du site
- Relecture L'Argus (résultats)
- Migration 0003
- Migration 0004
- Migration 0005
- Migration 0006
- Migration 0007
- Migration 0008
- Migration 0009
- Migration 0010
- Migration 0011
- Migration 0012
- Migration 0013
- Migration 0014
- Migration 0015
- Migration 0016
- Migration 0018
- Migration 0019
- Migration 0020
- Migration 0021
- Migration 0023
- Migration 0025
- Migration 0026
- Migration 0028
- Type Embedding
- Durcissement du serveur
- Service worker
- Vérification des sauvegardes
- Évaluation avec LLM

## God Nodes (most connected - your core abstractions)
1. `t()` - 187 edges
2. `User` - 182 edges
3. `api()` - 126 edges
4. `Shop` - 117 edges
5. `get_settings()` - 113 edges
6. `PartCategory` - 84 edges
7. `login()` - 70 edges
8. `UserVehicle` - 66 edges
9. `VehicleVariant` - 66 edges
10. `run_diagnosis()` - 62 edges

## Surprising Connections (you probably didn't know these)
- `Injections (SQL, XSS, prompt, formules Excel)` --references--> `clean_explanation()`  [EXTRACTED]
  docs/securite.md → backend/app/services/diagnosis/llm.py
- `Moteur de recommandation des magasins (5 signaux pondérés)` --implements--> `score_shop()`  [INFERRED]
  docs/cahier-des-charges.md → backend/app/services/recommendation.py
- `Plan en 12 étapes (état des étapes)` --references--> `score_shop()`  [EXTRACTED]
  docs/SUIVI.md → backend/app/services/recommendation.py
- `main()` --uses--> `DtcCode`  [INFERRED]
  data/scripts/import_obdex.py → backend/app/models.py
- `load_source()` --uses--> `KnowledgeChunk`  [INFERRED]
  data/pipeline/load.py → backend/app/models.py

## Import Cycles
- 2-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/models.py`
- 3-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/models.py`

## Hyperedges (group relationships)
- **Chaîne données externes → licence → pipeline → entraînement** — data_sources, _claude_skills_ajouter_source_donnees_skill, data_processed_report, data_pipeline_run, data_pipeline_taxonomy_map [INFERRED 0.85]
- **Forums francophones sous accord déclaré, étiquetés par label_quality et anonymisés** — data_sources_largus_forum, data_sources_techniconnexion, data_sources_largus_forum_label_quality, data_sources_largus_forum_anonymisation, data_test_readme_largus_test [INFERRED 0.85]
- **Protocole d'évaluation séparant entraînement, réglage et mesure** — data_test_readme_oran_test, data_test_readme_dev_fr_synthetique, data_test_readme_largus_test, docs_cahier_des_charges_variantes_experiences, ml_evaluate [INFERRED 0.85]
- **Sélection du modèle de diagnostic par la règle « aucun recul »** — docs_suivi_regle_aucun_recul, docs_suivi_modele_v3, docs_suivi_modele_v4_plafond, docs_suivi_camembert, docs_suivi_grand_jeu_de_controle [EXTRACTED 1.00]
- **Conformité et sécurité avant la mise en ligne** — docs_plan_mise_en_ligne_loi_18_07, docs_plan_mise_en_ligne_declaration_anpdp, docs_plan_mise_en_ligne_a_faire_avant_d_ouvrir, docs_securite_reste_a_faire, docs_demo_soutenance_purge_demo [INFERRED 0.85]
- **Informations à part jointes au diagnostic (texte, voyants, bruit)** — docs_suivi_voyants_du_tableau_de_bord, docs_suivi_bruit_du_moteur_dans_le_diagnostic, docs_suivi_modele_general_des_sons, docs_suivi_description_d_un_seul_mot [INFERRED 0.75]
- **Quatre variantes de diagnostic comparées (A, B, C, D)** — ml_readme_variante_a_tf_idf_regression_logistique, ml_readme_variante_b_encodeur_multilingue_affine, ml_readme_variante_c_recherche_modele_de_langage, ml_readme_variante_d_chaine_complete [EXTRACTED 1.00]
- **Chaîne LoRA Kaggle → GGUF → llama.cpp** — ml_kaggle_readme_carnet_03_lora_llm, ml_kaggle_readme_carnet_04_fusion_gguf, ml_readme_gguf_q4_k_m, ml_readme_gguf_q8_0, ml_readme_llama_cpp [EXTRACTED 1.00]
- **Jeux de contrôle jamais vus (règle de mise en service)** — ml_readme_controle_ecriture_oran, ml_readme_controle_largus, ml_readme_controle_techniconnexion, ml_kaggle_readme_regle_mise_en_service [INFERRED 0.85]
- **Progression sur l'écriture d'Oran (audit -> darija -> exemples -> deux niveaux)** — ml_results_20261118_1756_audit_keyword_audit_écriture_d_oran__mots_clés, ml_results_20261118_1805_darija_keyword_normalisation_darija__mots_clés, ml_results_20261118_1817_darija_exemples_keyword_exemples_darija__mots_clés, ml_results_20261124_1205_deux_niveaux_hybride_deux_niveaux_en_hybride [INFERRED 0.85]
- **Jeux d'évaluation du diagnostic** — ml_results_20261117_1533_hybride_int8_10x256_dev_fr_synthetique, ml_results_20261117_1533_hybride_int8_10x256_demo_cases, ml_results_20261118_1756_audit_keyword_audit_ecriture_oran, ml_results_20261118_1801_controle_avant_keyword_audit_ecriture_oran_controle [EXTRACTED 1.00]
- **Intégration de L'Argus (relecture, poids, familles)** — ml_results_20261124_0823_largus_famille_largus_forum, ml_results_20261124_0900_relecture_largus_forum_relecture_etiquettes, ml_results_20261124_0900_relecture_largus_forum_quality_weight, ml_results_20261124_1201_deux_niveaux_reglage_classifieur_deux_niveaux, ml_results_20261124_1201_deux_niveaux_reglage_familles_largus_fort_a0_25_20261124 [INFERRED 0.85]
- **Série d'essais de vitesse (actuel, q400, int8, p6, q600)** — ml_results_20261126_1544_vitesse_actuel_rapport, ml_results_20261126_1604_vitesse_400_int8_rapport, ml_results_20261126_1622_vitesse_400_rapport, ml_results_20261126_1638_vitesse_400_p6_rapport, ml_results_20261126_1652_vitesse_600_rapport [INFERRED 0.85]
- **Série exemples réels L'Argus** — ml_results_20261126_1410_exemples_reels_rapport, ml_results_20261126_1412_exemples_reels_et_cas_rapport, ml_results_20261126_1412_exemples_reels_hybride_rapport, ml_results_20261126_1427_exemples_reels_194_hybride_rapport, ml_results_20261126_1531_reglage_alpha_reels_rapport [INFERRED 0.85]
- **Progression forums : en service -> V1 -> V2 -> V3 -> V4** — ml_results_20261127_0022_forums_techniconnexion_variante_en_service, ml_results_20261127_0022_forums_techniconnexion_variante_v1_reels_forums, ml_results_20261127_0022_forums_techniconnexion_variante_v2_reels_familles_forums, ml_results_20261127_0111_forums_v3_variante_v3_familles_nettoyees, ml_results_20261127_0132_forums_v4_variante_v4n [INFERRED 0.85]
- **Comparaison CamemBERT et TF-IDF sur le classifieur à deux niveaux** — ml_results_20261127_0141_camembert_familles_camembert_familles, ml_results_20261127_0332_camembert_pieces_camembert_pieces, ml_results_20261127_0022_forums_techniconnexion_tfidf_lr_fault_reels [INFERRED 0.85]
- **Jeux de vrais cas privés (L'Argus, Techniconnexion)** — ml_results_20261127_0022_forums_techniconnexion_largus_test, ml_results_20261127_0022_forums_techniconnexion_largus_controle, ml_results_20261127_0022_forums_techniconnexion_techniconnexion_controle [INFERRED 0.85]

## Communities (187 total, 48 thin omitted)

### Community 0 - "Magasins : routeur et catalogue"
Cohesion: 0.06
Nodes (56): Shop, _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties(), geocode() (+48 more)

### Community 1 - "Équipe du magasin et pièces mises de côté"
Cohesion: 0.06
Nodes (34): PartHold, ShopActivity, ShopMember, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine() (+26 more)

### Community 2 - "Son du moteur et vecteurs"
Cohesion: 0.05
Nodes (39): Embedder, build_profile(), check_quality(), compare(), decode_wav(), features(), features_of(), frames_db() (+31 more)

### Community 3 - "Voyants et chaîne de diagnostic"
Cohesion: 0.06
Nodes (36): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), extract_dtc() (+28 more)

### Community 4 - "Configuration et contrôles de production"
Cohesion: 0.05
Nodes (42): main(), production_problems(), Settings, create_token(), decrypt_secret(), encrypt_secret(), _fernet(), totp_code() (+34 more)

### Community 5 - "Page Compte du client"
Cohesion: 0.06
Nodes (55): Account(), remove(), AccountPage(), CarForm(), report(), save(), Cars(), remove() (+47 more)

### Community 6 - "Compte client : voitures et signalements"
Cohesion: 0.09
Nodes (38): User, alerts(), _check(), _commit(), contacted_shops(), diagnoses(), fuel_delete(), fuel_list() (+30 more)

### Community 7 - "Schémas et validation des entrées"
Cohesion: 0.06
Nodes (32): AnswersRequest, check_password(), _clean_name(), ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso() (+24 more)

### Community 8 - "Tableau de bord voiture (entretien, pleins, prix)"
Cohesion: 0.07
Nodes (52): CarDash(), gauges(), MyRequests(), Shops(), ByKind, Data, Expenses(), Kind (+44 more)

### Community 9 - "Authentification (connexion, OTP, mots de passe)"
Cohesion: 0.11
Nodes (30): OtpCode, change_password(), _issue(), login(), logout(), logout_all(), me(), me_delete() (+22 more)

### Community 10 - "Journal de sécurité et administrateurs"
Cohesion: 0.06
Nodes (24): RevokedToken, SecurityEvent, _backup_hash(), clear_session_cookie(), client_hash(), client_ip(), ConsoleSms, current_claims() (+16 more)

### Community 11 - "Adresses (Nominatim) et tests d'inscription"
Cohesion: 0.07
Nodes (30): Geocoder, _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi() (+22 more)

### Community 12 - "Demandes, garages et dépannage (site)"
Cohesion: 0.09
Nodes (37): Answer, Req, Garage, Garages(), GaragesPage(), Offer, Rec, ShopsPage() (+29 more)

### Community 13 - "Classifieur à deux niveaux"
Cohesion: 0.08
Nodes (18): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, get_classifier(), load_classifier(), OnnxEncoderClassifier, train_baseline(), _EncodeurFamilles (+10 more)

### Community 14 - "Composants d'action du site"
Cohesion: 0.09
Nodes (41): act(), resolvePlate(), DiagnosisFeedback(), chooseOther(), send(), errMsg(), ShopAdmin(), respond() (+33 more)

### Community 15 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.14
Nodes (34): Carnet 04_fusion_gguf, Carnet 05_vecteurs, bge-reranker-v2-m3 (reclassement), Cas de démonstration (demo_cases), DenseIndex.ensure_reference (vecteurs des fiches recalculés), Jeu dev synthétique (dev_fr_synthetique), GGUF q4_k_m, GGUF q8_0 (+26 more)

### Community 16 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 17 - "Base de données et notifications push"
Cohesion: 0.07
Nodes (19): get_db(), make_engine(), send(), EndpointIn, Keys, push_config(), push_subscribe(), push_test() (+11 more)

### Community 18 - "Administration : signalements et journal"
Cohesion: 0.10
Nodes (22): AdminAction, PlateReport, resolve_report(), admin_actions(), admin_claim(), admin_import(), admin_merge(), admin_metrics() (+14 more)

### Community 19 - "Pipeline de données : traduction et chargement"
Cohesion: 0.11
Nodes (23): Carte du code, read_jsonl(), sha1(), write_jsonl(), dump(), export_training(), load_source(), summary() (+15 more)

### Community 20 - "Modèles de données (référentiels)"
Cohesion: 0.13
Nodes (28): Base, Commune, DtcCode, DtcPart, Fault, FaultPart, Model, NotificationSent (+20 more)

### Community 21 - "Inscription et espace magasin (site)"
Cohesion: 0.10
Nodes (33): FieldForm(), submit(), Claim, Inbox, Shop, ShopSpace(), cleanOpening(), DEFAULT_OPENING (+25 more)

### Community 22 - "Essais hybride et point zéro (résultats)"
Cohesion: 0.18
Nodes (37): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+29 more)

### Community 23 - "Tests de l'API"
Cohesion: 0.08
Nodes (22): Brand, cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes() (+14 more)

### Community 24 - "Application FastAPI (main)"
Cohesion: 0.08
Nodes (12): arabic_content(), health(), security_layer(), start_warmup(), unexpected_error(), warmup(), start_daily_loop(), get_reranker() (+4 more)

### Community 25 - "Photos (media)"
Cohesion: 0.08
Nodes (17): clean_jpeg(), DbStorage, Storage, _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien() (+9 more)

### Community 26 - "Hébergement d'essai (Supabase, Space)"
Cohesion: 0.13
Nodes (21): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+13 more)

### Community 27 - "Page de résultat du diagnostic"
Cohesion: 0.08
Nodes (32): Cause, DiagnosticResult(), answer(), Family, Part, PartLabel(), Question, Ref (+24 more)

### Community 28 - "Configuration et traduction"
Cohesion: 0.09
Nodes (12): localize(), _long_phrases(), _lower(), table(), translate(), _vend(), _error_messages(), _french_texts() (+4 more)

### Community 29 - "Recherche dense (index de vecteurs)"
Cohesion: 0.09
Nodes (7): get_embedder(), DenseIndex, Hit, HybridIndex, KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 30 - "Photos en base et variantes de véhicules"
Cohesion: 0.10
Nodes (23): MediaBlob, VehicleVariant, login(), test_entretiens_a_faire_dans_la_liste_des_voitures(), test_diagnostic_rattache_a_la_voiture_et_historique(), test_profil_obligatoire_et_facultatif(), test_signalement_puis_liberation_du_matricule(), test_suppression_du_compte_efface_voitures_et_profil() (+15 more)

### Community 31 - "Véhicules et routes publiques"
Cohesion: 0.13
Nodes (20): VehicleRequest, brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers(), diagnosis_get() (+12 more)

### Community 32 - "Source L'Argus"
Cohesion: 0.11
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 33 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 34 - "Rôles et réglages (dépendances)"
Cohesion: 0.10
Nodes (14): get_settings(), require_role(), dep(), get_index(), FakeEmbedder, FakeReranker, hybrid(), test_garde_fou_vectoriel_absent_en_mode_mots_cles() (+6 more)

### Community 35 - "Source Techniconnexion"
Cohesion: 0.09
Nodes (16): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+8 more)

### Community 36 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.10
Nodes (31): DALIL : suivi du projet, Application Android (Capacitor), Audit du texte de tout le site, Bruit du moteur joint au diagnostic (migration 0026), CamemBERT (familles et pièces, Kaggle), Carnet d'entretien, 5 pannes types ajoutées (fusibles, filtre gazole, sonde, préchauffage, bimasse), Classifieur à deux niveaux (familles L'Argus, alpha 0,25) (+23 more)

### Community 37 - "Fiche d'un magasin (site)"
Cohesion: 0.09
Nodes (26): ago(), Family, Named, Product, Reviews, Shop, ShopMap, ShopPage() (+18 more)

### Community 38 - "Entraînement du modèle de référence"
Cohesion: 0.11
Nodes (16): fiche_examples(), load_examples(), test_banc_evaluation(), build(), explanation(), french_examples(), seed_rows(), load_cases() (+8 more)

### Community 39 - "Pipeline : outils communs"
Cohesion: 0.16
Nodes (16): client(), download(), get_json(), Record, collectors(), collect(), collect_complaints(), collect_recalls() (+8 more)

### Community 40 - "Page d'administration"
Cohesion: 0.11
Nodes (27): Admin(), resetPassword(), upload(), Metrics, pct(), PlateReport, SecEvent, SecReport (+19 more)

### Community 41 - "Affiche QR et équipe (site)"
Cohesion: 0.11
Nodes (24): Poster(), PosterPage(), Qr(), Shop, PageLoading(), Loading(), LogoMark(), day() (+16 more)

### Community 42 - "Page d'accueil"
Cohesion: 0.11
Nodes (23): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+15 more)

### Community 43 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 44 - "Statistiques du magasin"
Cohesion: 0.16
Nodes (14): SearchEvent, ShopEvent, category_lineage(), offers(), _aware(), demand_near(), fast_reply(), _period() (+6 more)

### Community 45 - "Recommandation des magasins"
Cohesion: 0.19
Nodes (22): freshness(), proximity(), rank(), recommend(), reliability(), score_shop(), ScoredShop, ShopSignals (+14 more)

### Community 46 - "Sessions de diagnostic et retours"
Cohesion: 0.16
Nodes (17): ContactEvent, DiagnosisSession, Feedback, _aware(), reviews(), verified_feedback(), _free_category(), _shop() (+9 more)

### Community 47 - "Contrôle sonore du véhicule"
Cohesion: 0.20
Nodes (14): VehicleSoundCheck, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check(), sound_listen(), sound_reference() (+6 more)

### Community 48 - "Sons : assemblage et OSM"
Cohesion: 0.14
Nodes (19): fetch(), main(), aimechanic(), assign_split(), audioset(), cardiag(), clips_of(), dcase() (+11 more)

### Community 49 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 50 - "Démonstration de soutenance"
Cohesion: 0.14
Nodes (14): _clear_user(), main(), purge(), run(), _variant(), MaintenanceRecord, PriceWatch, VehicleDocument (+6 more)

### Community 51 - "Abonnements push"
Cohesion: 0.16
Nodes (16): PushSubscription, ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client(), test_envoi_reel_abonnement_perime_supprime(), test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client() (+8 more)

### Community 52 - "Blocage après échecs (FailureLock)"
Cohesion: 0.13
Nodes (8): FailureLock, RateLimiter, redis_client(), test_limite_globale_par_adresse(), test_limiteur_ne_grossit_pas_sans_fin(), test_limiteurs_partages_dans_redis(), test_trop_de_sms_pour_un_meme_numero(), test_limite_d_essais_par_vrai_client_derriere_le_relais()

### Community 53 - "Interface du modèle de langage"
Cohesion: 0.11
Nodes (10): AnthropicProvider, build_user_message(), _CallBudget, get_llm(), LLMProvider, OpenAICompatProvider, _parse_json(), rerank_with_llm() (+2 more)

### Community 54 - "Registre des sources de données"
Cohesion: 0.13
Nodes (15): Context, SourceSpec, aggregate(), _band(), collect(), _n(), _pct(), rfr_categories() (+7 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Catalogue et recherche de pièces"
Cohesion: 0.16
Nodes (13): resolve_category(), resolve_variants(), search_categories(), normalize(), parse_specialties(), _first_phone(), _float(), import_products() (+5 more)

### Community 57 - "Dépendances du site"
Cohesion: 0.10
Nodes (24): dependencies, leaflet@^1.9.4, next@^15.5.29, qrcode-generator@2.0.4, react@^19.3.1, react-dom@^19.3.1, devDependencies, @playwright/test@^1.65.1 (+16 more)

### Community 58 - "Demandes de pièces et réponses"
Cohesion: 0.18
Nodes (21): PartCategory, PartRequest, RequestResponse, part_request_create(), part_request_inbox(), part_request_respond(), _cat(), _owned_shop() (+13 more)

### Community 59 - "Historique des prix"
Cohesion: 0.16
Nodes (12): PricePoint, price_history_view(), _aware(), lowest(), _month_ends(), _point(), _points(), _record_prices() (+4 more)

### Community 60 - "Darija"
Cohesion: 0.14
Nodes (13): _ar_word(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), strip_accents(), test_arabe_incompris_message_clair(), test_diagnostic_en_darija() (+5 more)

### Community 61 - "Import OpenStreetMap"
Cohesion: 0.15
Nodes (11): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), safe_cell() (+3 more)

### Community 62 - "Voitures du client et revente"
Cohesion: 0.20
Nodes (14): UserVehicle, VehicleTransfer, _plate(), transfer_accept(), transfer_preview(), vehicle_label(), accept(), _aware() (+6 more)

### Community 63 - "Cahier des charges"
Cohesion: 0.11
Nodes (18): Dépendances ML (torch CPU, transformers) pour recherche hybride, OpenStreetMap (ODbL), magasins et garages d'Oran, Cahier des charges DALIL, Acteurs et parcours (automobiliste, mécanicien, magasin, administrateur), API REST /api/v1, Architecture : une API, trois moteurs, une base PostgreSQL/PostGIS/pgvector, Chaîne de diagnostic (normalisation, recherche, classification, synthèse), Données magasins d'Oran (phase A collecte, phase B libre-service, fraîcheur) (+10 more)

### Community 64 - "Sources de données et licences"
Cohesion: 0.15
Nodes (23): Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), Fiche source CVFFAD (Chine, CC BY 4.0, synthétique), Exemples d'amorçage synthétiques du classifieur, Fiches de pannes DALIL (seed/faults.json), Lexique darija → français, Fiche source DVSA MOT (Royaume-Uni, OGL v3.0) (+15 more)

### Community 65 - "Papiers de la voiture (site)"
Cohesion: 0.14
Nodes (21): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+13 more)

### Community 66 - "Application Android (Capacitor)"
Cohesion: 0.11
Nodes (21): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+13 more)

### Community 67 - "Reclassement par familles (entraînement)"
Cohesion: 0.18
Nodes (12): Commandes du projet (tests, migrations, seed, pipeline, ML, mobile, sécurité), main(), main(), is_val(), main(), reels(), write(), family_rows() (+4 more)

### Community 68 - "Rappels constructeurs"
Cohesion: 0.18
Nodes (13): KnowledgeChunk, brand_key(), car_identity(), for_car(), _generation_after(), index(), _index(), norm() (+5 more)

### Community 69 - "Extraction des causes et Ouedkniss"
Cohesion: 0.18
Nodes (13): _days(), brand_name(), engine_of(), fuel_of(), main(), model_key(), pct(), _plain() (+5 more)

### Community 70 - "Tests de la chaîne LLM"
Cohesion: 0.17
Nodes (15): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+7 more)

### Community 71 - "Pipeline de données (cœur)"
Cohesion: 0.13
Nodes (16): chunk_rows(), LicenseError, _rec(), test_chaque_source_a_sa_fiche_et_sa_licence(), test_chargement_refuse_sans_licence(), test_correspondance_anglais(), test_decoupage_en_phrases(), test_glossaire_signale_les_termes_mal_traduits() (+8 more)

### Community 72 - "Téléchargement des sons"
Cohesion: 0.20
Nodes (12): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+4 more)

### Community 73 - "Pleins de carburant"
Cohesion: 0.19
Nodes (12): FuelFill, _fill_fuel(), fuel_add(), fuel_update(), FuelIn, check_order(), fill_out(), fills() (+4 more)

### Community 74 - "Jeu d'entraînement commun"
Cohesion: 0.17
Nodes (11): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text(), is_val() (+3 more)

### Community 75 - "Sécurité de DALIL (docs)"
Cohesion: 0.12
Nodes (19): Sécurité de DALIL, Sécurité de l'application mobile et de la PWA, Authentification (scrypt, blocage par numéro), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot), Contrôle d'accès (404 identique, jeton de diagnostic), Cookie HttpOnly et protection CSRF (X-DALIL-CSRF), CSP avec nonce et en-têtes, Données sensibles (HTTPS, no-store, service worker) (+11 more)

### Community 76 - "Recherche de pièces (site)"
Cohesion: 0.12
Nodes (14): Family, Hit, PartsPage(), RefHit, Brand, Hit, Model, modelYears() (+6 more)

### Community 77 - "Migration 0001 (schéma initial)"
Cohesion: 0.14
Nodes (6): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade()

### Community 78 - "Relecture des étiquettes"
Cohesion: 0.19
Nodes (12): _rows(), test_intervalle_wilson(), test_separateur_unicode_dans_un_texte(), test_tirage_stratifie_et_mesure(), labelled(), main(), measure(), part_names() (+4 more)

### Community 79 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 80 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 81 - "Génération des carnets Kaggle"
Cohesion: 0.15
Nodes (12): main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement, GPU T4 gratuit de Kaggle (+4 more)

### Community 82 - "Jeu de test d'Oran"
Cohesion: 0.17
Nodes (10): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), convert(), _fuzzy(), main(), _slugs() (+2 more)

### Community 83 - "Inscription des magasins (horaires)"
Cohesion: 0.17
Nodes (9): _hh(), hours_text(), nearest_commune(), _norm(), open_status(), possible_duplicates(), similar_names(), today_algiers() (+1 more)

### Community 84 - "Plan référentiel et données"
Cohesion: 0.19
Nodes (15): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+7 more)

### Community 85 - "Entretien des voitures"
Cohesion: 0.16
Nodes (10): _bucket(), main(), run(), loop(), add_months(), due_count(), due_items(), items() (+2 more)

### Community 86 - "Audit du texte (e2e)"
Cohesion: 0.19
Nodes (7): rows, uniq, ADMIN_PHONE, makeCatalog(), OTP, sessionToken(), VENV

### Community 87 - "Vérification des causes"
Cohesion: 0.25
Nodes (10): afficher(), bilan(), enregistrer(), excerpt(), load_ver(), main(), principal_faults(), score() (+2 more)

### Community 88 - "Produits et comparaison des prix"
Cohesion: 0.26
Nodes (9): Product, ShopCategory, _mark_observed(), _cat(), _shop(), test_les_plus_pres_d_abord_ou_le_moins_cher(), test_meilleure_offre_compatible_d_abord(), test_neuf_ou_occasion() (+1 more)

### Community 89 - "Garages et mécaniciens"
Cohesion: 0.22
Nodes (9): garages_recommend(), family_of(), match(), recommend(), roadside(), specialty_names(), haversine_km(), _garage() (+1 more)

### Community 90 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.15
Nodes (11): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Redis facultatif pour limiteurs partagés, fakeredis en test, CLAUDE.md : consignes pour Claude Code, Démonstration de soutenance rejouable (app.demo_soutenance), Jeux de test privés hors git (L'Argus 104 cas, contrôle Techniconnexion), Suivi docs/SUIVI.md (lu au début, mis à jour après chaque étape), Magasins de démonstration fictifs, Plan de réalisation en 12 étapes (+3 more)

### Community 91 - "Tests e2e (avis, son, chargement)"
Cohesion: 0.15
Nodes (5): PY_PATH, inscrireAvecVoiture(), uniq(), WEB_ENV, @playwright/test

### Community 92 - "Export des retours"
Cohesion: 0.23
Nodes (7): export(), main(), principal_faults(), scrub(), _cat(), _diag(), test_retours_deviennent_des_exemples()

### Community 93 - "Compte : papiers et passages"
Cohesion: 0.20
Nodes (10): _clean(), _fill_paper(), _fill_visit(), MaintenanceIn, paper_add(), paper_update(), PaperIn, TransferAcceptIn (+2 more)

### Community 94 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 95 - "RappelConso et taxonomie"
Cohesion: 0.33
Nodes (9): collect(), categories_fr(), family_fr(), family_of(), _match(), _norm(), reconcile(), taxonomy() (+1 more)

### Community 96 - "Sauvegardes chiffrées"
Cohesion: 0.19
Nodes (13): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+5 more)

### Community 97 - "Étude du marché algérien"
Cohesion: 0.16
Nodes (13): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+5 more)

### Community 98 - "Captures d'écran (e2e)"
Cohesion: 0.16
Nodes (5): uniq, changed, newest(), SOURCES, stamp

### Community 99 - "Tests entretien"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 100 - "Tests pleins"
Cohesion: 0.22
Nodes (9): _car(), _d(), _f(), test_hausse_anormale(), test_phrase_de_hausse_comprise_par_le_diagnostic(), test_plein_a_plein_avec_plein_partiel(), test_pleins_non_transmis_a_la_revente(), test_pleins_par_l_api() (+1 more)

### Community 102 - "Banc d'évaluation"
Cohesion: 0.21
Nodes (8): ranked_parts(), run(), Audit d'écriture d'Oran (48 cas, réglage), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), Jeu de test L'Argus (104 vrais cas), Jeu de test d'Oran (référence du mémoire)

### Community 104 - "Papiers de la voiture (service)"
Cohesion: 0.32
Nodes (6): vehicle_out(), alerts(), current(), doc_out(), history(), status()

### Community 106 - "Essais à Oran (protocole)"
Cohesion: 0.18
Nodes (12): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+4 more)

### Community 107 - "Plan côté magasin"
Cohesion: 0.27
Nodes (11): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+3 more)

### Community 108 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 109 - "Migrations Alembic (env)"
Cohesion: 0.24
Nodes (4): admin_headers(), client(), db(), _db()

### Community 110 - "Dépenses et passages au garage"
Cohesion: 0.31
Nodes (5): MaintenanceVisit, _by_kind(), lines(), summary(), _visit_kind()

### Community 111 - "Import des références"
Cohesion: 0.24
Nodes (5): admin_refs_import(), _check_xlsx(), ImportRefused, read_table(), read_upload()

### Community 112 - "Codes OTP et espace magasin"
Cohesion: 0.24
Nodes (6): new_otp(), _owner(), test_catalogue_d_une_fiche_non_validee_cache_au_public(), test_code_fixe_des_tests_seulement_avec_les_sms_de_console(), test_les_exemples_du_modele_s_importent_sans_erreur(), test_mode_console_annonce_sans_donner_le_code()

### Community 113 - "Bruits au diagnostic"
Cohesion: 0.33
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 114 - "Anonymisation Ouedkniss"
Cohesion: 0.29
Nodes (4): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub()

### Community 115 - "Entraînement des sons"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 116 - "Skill ajouter-source-donnees"
Cohesion: 0.22
Nodes (7): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Module de collecte collect(ctx) -> Iterator[Record], rejouable, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Modèle de données (tables shops, products, faults, knowledge_chunks…)

### Community 117 - "Construction du référentiel véhicules"
Cohesion: 0.29
Nodes (5): clean_name(), _dump(), main(), norm(), variants_for()

### Community 118 - "Production : durcissement des conteneurs"
Cohesion: 0.20
Nodes (10): cap_drop, depends_on, read_only, restart, security_opt, tmpfs, volumes, condition (+2 more)

### Community 119 - "Démonstration (docs)"
Cohesion: 0.24
Nodes (8): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Modèle de langage affiné Qwen3-4B + LoRA

### Community 120 - "Plan de l'étape 8"
Cohesion: 0.22
Nodes (9): Étape 8 : plan de la chaîne de diagnostic, Cache des réponses de diagnostic, Critère de fin : 20 cas démo, hors sujet, aucune référence générée, Indicateur de progression, Recherche hybride (Qwen3-Embedding + bge-reranker), Repli automatique si le modèle de langage ne répond pas, Variante D (chaîne complète + modèle affiné), Panne silencieuse du reclassement au démarrage (+1 more)

### Community 121 - "Icônes Android"
Cohesion: 0.22
Nodes (6): DENSITIES, png(), require, RES, sharp, symbol

### Community 122 - "Règles de sûreté"
Cohesion: 0.33
Nodes (3): text_is_dangerous(), test_entretien_pas_dangereux(), test_voyant_d_huile_dangereux()

### Community 123 - "Tests papiers"
Cohesion: 0.42
Nodes (7): _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils(), test_magasins_contactes_et_passage_relie_au_magasin(), test_papier_expire_corrige_puis_supprime(), test_papiers_refus_et_voiture_d_un_autre()

### Community 124 - "Production : service"
Cohesion: 0.22
Nodes (9): build, environment, restart, security_opt, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+1 more)

### Community 125 - "Icônes du site"
Cohesion: 0.22
Nodes (4): favicons, out, PUB, symbolInner

### Community 126 - "docker-compose de production"
Cohesion: 0.25
Nodes (7): services, volumes, cache, caddy_config, caddy_data, pgdata, uploads

### Community 127 - "Production : base"
Cohesion: 0.25
Nodes (8): depends_on, environment, image, ports, restart, volumes, DALIL_DOMAIN, caddy

### Community 128 - "Fiche téléphone (e2e)"
Cohesion: 0.25
Nodes (3): constats, mesures, report

### Community 129 - "Construction de l'APK"
Cohesion: 0.25
Nodes (5): ANDROID, env, out, ROOT, TOOLS

### Community 132 - "Import OBDex"
Cohesion: 0.48
Nodes (5): _as_list(), _first(), iter_records(), main(), make_translator()

### Community 133 - "Jeux de test (docs)"
Cohesion: 0.29
Nodes (6): Jeux de test (data/test), Audit d'écriture d'Oran (darija, SMS) et son contrôle, 20 cas de démonstration (critère de l'étape 8), Jeu de réglage dev_fr_synthetique (55 cas), Jeu de test L'Argus privé (104 vrais cas), Jeu de test figé d'Oran (200 cas réels annotés par des mécaniciens)

### Community 134 - "Production : site"
Cohesion: 0.33
Nodes (7): build, DALIL_API_INTERNAL, NEXT_PUBLIC_API_URL, WITH_ML, args, context, build

### Community 135 - "Production : web"
Cohesion: 0.29
Nodes (7): web, cap_drop, depends_on, read_only, restart, security_opt, tmpfs

### Community 136 - "Tests e2e de sécurité"
Cohesion: 0.33
Nodes (3): RFC-6238, phone(), uniq()

### Community 138 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 139 - "Installer un nouveau poste"
Cohesion: 0.33
Nodes (6): Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request

### Community 140 - "Test sur téléphone"
Cohesion: 0.40
Nodes (6): Pas à pas du jour de mise en ligne, Étape 9 : vérification sur un vrai téléphone, Parcours à cocher (automobiliste, mécanicien, magasin), Résultats des vérifications (3G, 360 px), Vérification automatique « comme un téléphone », Version de production du site (2,8 s au lieu de 17 s en 3G)

### Community 141 - "Middleware du site (CSP)"
Cohesion: 0.47
Nodes (5): API_ORIGIN, config, csp(), middleware(), proxy()

### Community 142 - "Scripts du site"
Cohesion: 0.33
Nodes (6): scripts, build, dev, start, test:e2e, typecheck

### Community 143 - "Fiche source L'Argus"
Cohesion: 0.60
Nodes (5): Fiche source Forum L'Argus (accord déclaré, français), Anonymisation des forums (auteurs, e-mails, liens, téléphones), Niveaux de confiance d'étiquette label_quality (solution, auteur, reponses, question), Fiche source Forum Techniconnexion (accord déclaré, robots ai-train=no), Réduction du bruit (citations blockquote, mentions du forum, clôtures de modérateurs)

### Community 144 - "Application Android (docs)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

## Knowledge Gaps
- **66 isolated node(s):** `DEBIAN_FRONTEND`, `RFC-6238`, `Suivi docs/SUIVI.md (lu au début, mis à jour après chaque étape)`, `Démonstration de soutenance rejouable (app.demo_soutenance)`, `Jeux de test privés hors git (L'Argus 104 cas, contrôle Techniconnexion)` (+61 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1144 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **48 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Étape 9 : vérification sur un vrai téléphone` connect `Test sur téléphone` to `Essais à Oran (protocole)`, `Suivi du projet (SUIVI.md)`, `Démonstration (docs)`?**
  _High betweenness centrality (0.263) - this node is a cross-community bridge._
- **Are the 155 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 155 INFERRED edges - model-reasoned connections that need verification._
- **What connects `DEBIAN_FRONTEND`, `RFC-6238`, `Suivi docs/SUIVI.md (lu au début, mis à jour après chaque étape)` to the rest of the system?**
  _66 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Magasins : routeur et catalogue` be split into smaller, more focused modules?**
  _Cohesion score 0.05512308015989901 - nodes in this community are weakly interconnected._
- **Why does `Vérification automatique « comme un téléphone »` connect `Test sur téléphone` to `Fiche téléphone (e2e)`?**
  _High betweenness centrality (0.262) - this node is a cross-community bridge._
- **Should `Équipe du magasin et pièces mises de côté` be split into smaller, more focused modules?**
  _Cohesion score 0.059298245614035086 - nodes in this community are weakly interconnected._
- **Why does `@playwright/test` connect `Tests e2e (avis, son, chargement)` to `Fiche téléphone (e2e)`, `Captures d'écran (e2e)`, `Parcours e2e`, `Tests e2e de sécurité`, `Tests e2e du compte`, `Audit du texte (e2e)`, `Dépendances du site`, `Icônes du site`?**
  _High betweenness centrality (0.241) - this node is a cross-community bridge._