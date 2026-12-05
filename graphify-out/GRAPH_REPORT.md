# Graph Report - DALIL  (2026-12-05)

## Corpus Check
- 510 files · ~543,464 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 52 file(s) not represented in the graph (top: (none) 12, .ipynb 11, .jsonl 4)

## Summary
- 4234 nodes · 12169 edges · 166 communities (139 shown, 27 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1155 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ca3ab4e1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Tableau de bord voiture (entretien, pleins, prix)
- account.py
- models.py
- re
- Pipeline de données : traduction et chargement (2)
- Magasins : routeur et catalogue
- Classifieur à deux niveaux
- Pipeline : outils communs
- schemas.py
- second_opinion.py
- Recherche dense (index de vecteurs)
- VehicleVariant
- magasins/[id]/page.tsx
- UserVehicle
- Hébergement d'essai (Supabase, Space)
- seed.py
- Tests de l'API
- Inscription et espace magasin (site)
- get_settings
- auth.py
- docker-compose local
- Chaîne ML et carnets Kaggle (docs)
- Vérification des causes
- Affiche QR et équipe (site)
- Équipe du magasin et pièces mises de côté (2)
- Shop
- Demandes, garages et dépannage (site) (2)
- Loading
- Essais hybride et point zéro (résultats)
- totp_code
- price_watch_add
- Suivi du projet (SUIVI.md)
- app/page.tsx
- Source Techniconnexion
- Véhicules et routes publiques
- oran_commune
- Source L'Argus
- Administration : signalements et journal
- diagrammes.mjs
- Jeu de test d'Oran
- Règle hors sujet et audits d'Oran (résultats)
- Équipe du magasin et pièces mises de côté
- test_avis_prix.py
- t
- Intégration continue (ci.yml)
- Shop
- csv
- _fill_visit
- Plan référentiel et données
- api.ts
- numpy
- Forums et Techniconnexion (résultats)
- login
- routers/ratings.py
- Voyants et chaîne de diagnostic
- Écran du son moteur
- Consignes du projet (CLAUDE.md)
- Sécurité de DALIL (docs)
- Génération des carnets Kaggle
- Recommandation des magasins (2)
- Base de données et notifications push
- models.py
- json
- Papers.tsx
- Base
- Démonstration de soutenance (5 minutes)
- Commune
- recommendation.py
- Application Android (Capacitor)
- expenses.py
- Blocage après échecs (FailureLock)
- test_papiers.py
- Tests de la chaîne LLM
- Jeu d'entraînement commun
- imports.py
- test_statistiques_magasin.py
- import_osm.py
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- Adresses (Nominatim) et tests d'inscription
- Captures d'écran (e2e)
- Registre des sources de données (data/SOURCES.md)
- Essais à Oran (protocole)
- @playwright/test
- llm.py
- test_serie3.py
- Rappels constructeurs
- translation.py
- api
- evaluate.py
- darija.py
- production_problems
- run_diagnosis
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- vehicle_papers.py
- Maintenance.tsx
- choisirCommune
- KnowledgeChunk
- Lecture d'archives en flux
- hybrid
- generer_mld_mpd.py
- Tests entretien (2)
- test_pleins.py
- moteur.js
- Plan côté magasin
- Parcours e2e
- Tests Android
- pytest
- Skill « ajouter-source-donnees »
- Sauvegardes chiffrées
- Dependabot
- Bruits au diagnostic
- DALIL : diagrammes de cas d'utilisation (UML)
- Entraînement des sons
- owned_job
- garages.py
- Geocoder
- DALIL : modèle physique des données (MPD)
- Jeux de test (data/test)
- Production : durcissement des conteneurs
- Son du moteur et vecteurs (2) (2)
- Icônes Android
- compte.spec.ts
- Production : service
- Icônes du site
- DALIL : modèle organisationnel des traitements (MOT, Merise)
- docker-compose de production
- Production : base
- Fiche téléphone (e2e)
- Activité Android
- Clés VAPID
- PlateReport
- Production : site
- Production : web
- Dossier du mémoire
- Installer DALIL sur un nouveau PC
- test_demandes_de_piece_limitees_en_debit
- Production : contrôles de santé
- Base de données et notifications push (2)
- En-têtes de sécurité du site
- Relecture L'Argus (résultats)
- Durcissement du serveur
- Service worker
- Vérification des sauvegardes
- Évaluation avec LLM

## God Nodes (most connected - your core abstractions)
1. `t()` - 231 edges
2. `User` - 218 edges
3. `api()` - 159 edges
4. `Shop` - 130 edges
5. `get_settings()` - 117 edges
6. `PartCategory` - 96 edges
7. `VehicleVariant` - 77 edges
8. `login()` - 73 edges
9. `UserVehicle` - 72 edges
10. `run_diagnosis()` - 62 edges

## Surprising Connections (you probably didn't know these)
- `1. Comptes, géographie, sécurité et notifications` --references--> `MediaBlob`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `1. Comptes, géographie, sécurité et notifications` --references--> `OtpCode`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `4. Pièces et connaissances de diagnostic` --references--> `KnowledgeChunk`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `Voitures du client` --references--> `variant_id()`  [INFERRED]
  docs/memoire/05-MLD-modele-logique.md → backend/tests/test_api.py
- `Pièces et connaissances de diagnostic` --references--> `variant_id()`  [INFERRED]
  docs/memoire/05-MLD-modele-logique.md → backend/tests/test_api.py

## Import Cycles
- 2-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/models.py`
- 3-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/models.py`
- 4-file cycle: `backend/app/models.py -> backend/app/services/price_history.py -> backend/app/services/recommendation.py -> backend/app/services/ratings.py -> backend/app/models.py`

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

## Communities (166 total, 27 thin omitted)

### Community 0 - "Tableau de bord voiture (entretien, pleins, prix)"
Cohesion: 0.06
Nodes (56): Booklet, BookletPage(), day(), Visit, CarDash(), gauges(), Answer, MyRequests() (+48 more)

### Community 1 - "account.py"
Cohesion: 0.09
Nodes (33): _check(), _commit(), contacted_shops(), diagnoses(), fuel_delete(), fuel_list(), maintenance_history(), maintenance_undo() (+25 more)

### Community 2 - "models.py"
Cohesion: 0.04
Nodes (25): get_db(), make_engine(), health(), start_warmup(), Embedding, NotificationSent, RevokedToken, SecurityEvent (+17 more)

### Community 3 - "re"
Cohesion: 0.10
Nodes (23): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), build(), clean_commune(), clean_wilaya(), fetch() (+15 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.08
Nodes (36): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), export_training(), LicenseError, load_source(), summary() (+28 more)

### Community 5 - "Magasins : routeur et catalogue"
Cohesion: 0.05
Nodes (53): PartRequest, _can_see(), catalog_template(), contact_event(), feedback(), garage_specialties(), garages_recommend(), geocode() (+45 more)

### Community 6 - "Classifieur à deux niveaux"
Cohesion: 0.08
Nodes (19): Fault, FamilyRerankedClassifier, FaultClassifier, get_classifier(), load_classifier(), load_examples(), OnnxEncoderClassifier, train_baseline() (+11 more)

### Community 7 - "Pipeline : outils communs"
Cohesion: 0.09
Nodes (35): client(), download(), get_json(), Record, collectors(), collect(), Context, SourceSpec (+27 more)

### Community 8 - "schemas.py"
Cohesion: 0.06
Nodes (32): AnswersRequest, check_password(), _clean_name(), ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso() (+24 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.07
Nodes (33): export(), main(), principal_faults(), scrub(), SecondOpinion, AnswerIn, _clean(), opinion_answer() (+25 more)

### Community 10 - "Recherche dense (index de vecteurs)"
Cohesion: 0.09
Nodes (7): get_embedder(), DenseIndex, Hit, HybridIndex, KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 11 - "VehicleVariant"
Cohesion: 0.09
Nodes (15): Model, VehicleVariant, admin_metrics(), _clio(), _register(), test_suppression_du_compte_efface_les_voitures_des_clients(), test_type_de_compte_a_l_inscription(), test_voitures_des_clients_et_historique() (+7 more)

### Community 12 - "magasins/[id]/page.tsx"
Cohesion: 0.11
Nodes (25): ago(), Family, Named, Product, Reviews, Shop, ShopMap, ShopPage() (+17 more)

### Community 13 - "UserVehicle"
Cohesion: 0.19
Nodes (13): FuelFill, UserVehicle, _fill_fuel(), fuel_add(), fuel_update(), FuelIn, check_order(), fill_out() (+5 more)

### Community 14 - "Hébergement d'essai (Supabase, Space)"
Cohesion: 0.07
Nodes (38): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+30 more)

### Community 15 - "seed.py"
Cohesion: 0.20
Nodes (18): DtcCode, DtcPart, FaultPart, PartReference, _load(), main(), purge_demo(), _recode_old_oran() (+10 more)

### Community 16 - "Tests de l'API"
Cohesion: 0.06
Nodes (33): Brand, cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes() (+25 more)

### Community 17 - "Inscription et espace magasin (site)"
Cohesion: 0.10
Nodes (31): FieldForm(), submit(), cleanOpening(), DEFAULT_OPENING, HoursPicker(), Opening, WEEK, PinMap() (+23 more)

### Community 18 - "get_settings"
Cohesion: 0.08
Nodes (20): get_settings(), warmup(), require_role(), dep(), Embedder, get_reranker(), _load(), preimport() (+12 more)

### Community 19 - "auth.py"
Cohesion: 0.05
Nodes (51): main(), OtpCode, change_password(), _issue(), login(), logout(), logout_all(), me() (+43 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.12
Nodes (22): Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), DenseIndex.ensure_reference (vecteurs des fiches recalculés) (+14 more)

### Community 22 - "Vérification des causes"
Cohesion: 0.16
Nodes (13): build(), explanation(), french_examples(), afficher(), bilan(), enregistrer(), excerpt(), load_ver() (+5 more)

### Community 23 - "Affiche QR et équipe (site)"
Cohesion: 0.11
Nodes (24): ProfileForm(), save(), display, metadata, RootLayout(), viewport, NotFound(), LogoMark() (+16 more)

### Community 24 - "Équipe du magasin et pièces mises de côté (2)"
Cohesion: 0.11
Nodes (20): ShopActivity, ShopMember, User, _member(), _member_out(), MemberIn, MemberPatch, _perms() (+12 more)

### Community 25 - "Shop"
Cohesion: 0.11
Nodes (14): _commit_shop(), _phone_free(), shop_create(), shop_patch(), _hh(), hours_text(), nearby_claimable(), nearest_commune() (+6 more)

### Community 26 - "Demandes, garages et dépannage (site) (2)"
Cohesion: 0.08
Nodes (50): Garage, Garages(), GaragesPage(), Offer, Rec, ShopMap, Shops(), ShopsPage() (+42 more)

### Community 27 - "Loading"
Cohesion: 0.06
Nodes (51): Poster(), PosterPage(), Qr(), Shop, Claim, errMsg(), Inbox, Shop (+43 more)

### Community 28 - "Essais hybride et point zéro (résultats)"
Cohesion: 0.18
Nodes (37): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+29 more)

### Community 29 - "totp_code"
Cohesion: 0.29
Nodes (4): totp_code(), totp_match(), test_abonnement_aux_notifications_vers_une_adresse_quelconque_refuse(), test_code_totp_conforme_a_la_norme()

### Community 30 - "price_watch_add"
Cohesion: 0.12
Nodes (16): _fill_paper(), paper_add(), paper_update(), PaperIn, _plate(), plate_report(), price_watch_add(), price_watch_seen() (+8 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (30): DALIL en ligne (tunnel Cloudflare), Recherche hybride (Qwen3-Embedding + bge-reranker), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique (+22 more)

### Community 32 - "app/page.tsx"
Cohesion: 0.12
Nodes (23): Due, Home(), submit(), lastSummary(), upkeepWhen(), da(), PriceWatches(), act() (+15 more)

### Community 33 - "Source Techniconnexion"
Cohesion: 0.08
Nodes (21): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+13 more)

### Community 34 - "Véhicules et routes publiques"
Cohesion: 0.10
Nodes (23): VehicleRequest, owned_job(), brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers() (+15 more)

### Community 35 - "oran_commune"
Cohesion: 0.24
Nodes (10): oran_commune(), _owner(), test_doublon_probable_signale_a_l_administrateur(), test_fermeture_exceptionnelle_et_reconfirmation(), test_fiche_de_l_equipe_proposee_puis_revendiquee_apres_appel(), test_inscription_guidee_par_adresse(), test_recherche_adresse_reservee_aux_comptes(), test_verification_par_appel_refus_avec_motif_puis_correction() (+2 more)

### Community 36 - "Source L'Argus"
Cohesion: 0.09
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 37 - "Administration : signalements et journal"
Cohesion: 0.12
Nodes (16): MechanicJob, _date(), _fill(), garage_of(), _job(), job_create(), job_delete(), job_get() (+8 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (20): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+12 more)

### Community 39 - "Jeu de test d'Oran"
Cohesion: 0.13
Nodes (11): _generateur(), test_schema_du_memoire_a_jour(), test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), convert(), _fuzzy() (+3 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "Équipe du magasin et pièces mises de côté"
Cohesion: 0.14
Nodes (15): PartHold, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action(), shop_holds() (+7 more)

### Community 42 - "test_avis_prix.py"
Cohesion: 0.08
Nodes (26): Feedback, PricePoint, _aware(), lowest(), _month_ends(), _point(), _points(), _record_prices() (+18 more)

### Community 43 - "t"
Cohesion: 0.05
Nodes (69): Account(), remove(), AccountPage(), CarForm(), report(), save(), Cars(), remove() (+61 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "Shop"
Cohesion: 0.10
Nodes (26): AdminAction, Shop, ShopClaim, admin_actions(), admin_claim(), admin_import(), admin_merge(), admin_plate_report_resolve() (+18 more)

### Community 46 - "csv"
Cohesion: 0.11
Nodes (25): decode_wav(), test_banc_evaluation(), fetch(), main(), aimechanic(), assign_split(), audioset(), cardiag() (+17 more)

### Community 47 - "_fill_visit"
Cohesion: 0.14
Nodes (11): _clean(), _fill_visit(), maintenance_done(), maintenance_visit_update(), MaintenanceIn, visit_out(), _visit_values(), check() (+3 more)

### Community 48 - "Plan référentiel et données"
Cohesion: 0.11
Nodes (25): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+17 more)

### Community 49 - "api.ts"
Cohesion: 0.06
Nodes (39): Check, Item, load(), Mark, Saved, UsedCarPage(), fetchCheck(), start() (+31 more)

### Community 50 - "numpy"
Cohesion: 0.06
Nodes (42): VehicleSoundCheck, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check(), sound_listen(), sound_reference() (+34 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "login"
Cohesion: 0.09
Nodes (26): ConsolePush, login(), test_diagnostic_rattache_a_la_voiture_et_historique(), test_profil_obligatoire_et_facultatif(), test_signalement_puis_liberation_du_matricule(), test_suppression_du_compte_efface_voitures_et_profil(), test_voitures_et_matricule_unique(), _variant() (+18 more)

### Community 53 - "routers/ratings.py"
Cohesion: 0.09
Nodes (24): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+16 more)

### Community 54 - "Voyants et chaîne de diagnostic"
Cohesion: 0.08
Nodes (21): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), non_fault_question() (+13 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.17
Nodes (6): CLAUDE.md : consignes pour Claude Code, Application Android Capacitor, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), Application mobile et PWA (APK sans secret, version commerciale https), Application Android (Capacitor) et PWA, GRAPH_REPORT.md

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.09
Nodes (26): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+18 more)

### Community 58 - "Génération des carnets Kaggle"
Cohesion: 0.13
Nodes (13): main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement, GPU T4 gratuit de Kaggle (+5 more)

### Community 59 - "Recommandation des magasins (2)"
Cohesion: 0.12
Nodes (29): PartCategory, Product, ProductFitment, SearchEvent, ShopBrand, ShopCategory, ShopEvent, part_request_create() (+21 more)

### Community 60 - "Base de données et notifications push"
Cohesion: 0.08
Nodes (19): PushSubscription, send(), EndpointIn, Keys, push_config(), push_subscribe(), push_test(), push_unsubscribe() (+11 more)

### Community 61 - "models.py"
Cohesion: 0.03
Nodes (32): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+24 more)

### Community 62 - "json"
Cohesion: 0.07
Nodes (35): build_pipeline(), fiche_examples(), Commandes du projet, dump(), _as_list(), _first(), iter_records(), main() (+27 more)

### Community 63 - "Papers.tsx"
Cohesion: 0.14
Nodes (21): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+13 more)

### Community 64 - "Base"
Cohesion: 0.12
Nodes (24): Base, _clear_user(), main(), purge(), run(), _variant(), ContactEvent, DiagnosisSession (+16 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.15
Nodes (14): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Pas à pas du jour de mise en ligne (+6 more)

### Community 66 - "Commune"
Cohesion: 0.12
Nodes (11): Commune, Wilaya, CommuneFinder, name_key(), place(), wilaya_out(), WilayaFilter, test_communes_d_oran_recodees_sans_changer_d_identifiant() (+3 more)

### Community 67 - "recommendation.py"
Cohesion: 0.12
Nodes (30): freshness(), proximity(), rank(), rated(), reliability(), score_shop(), ScoredShop, ShopSignals (+22 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.11
Nodes (21): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+13 more)

### Community 69 - "expenses.py"
Cohesion: 0.16
Nodes (10): _by_kind(), lines(), summary(), _visit_kind(), add_months(), due_count(), due_items(), schedule() (+2 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.13
Nodes (8): FailureLock, RateLimiter, redis_client(), test_limite_globale_par_adresse(), test_limiteur_ne_grossit_pas_sans_fin(), test_limiteurs_partages_dans_redis(), test_trop_de_sms_pour_un_meme_numero(), test_limite_d_essais_par_vrai_client_derriere_le_relais()

### Community 71 - "test_papiers.py"
Cohesion: 0.23
Nodes (11): admin_headers(), client(), db(), _db(), _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils() (+3 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.17
Nodes (15): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+7 more)

### Community 73 - "Jeu d'entraînement commun"
Cohesion: 0.16
Nodes (12): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text(), is_val() (+4 more)

### Community 74 - "imports.py"
Cohesion: 0.11
Nodes (18): resolve_category(), resolve_variants(), search_categories(), normalize(), parse_specialties(), _check_xlsx(), _first_phone(), _float() (+10 more)

### Community 75 - "test_statistiques_magasin.py"
Cohesion: 0.29
Nodes (10): test_prix_suivi_baisse_puis_vu(), test_prix_suivi_piece_sans_prix_puis_disponible(), _cat(), _client(), _shop(), test_acces_aux_statistiques(), test_apparitions_et_vues_une_fois_par_client_et_par_jour(), test_badge_repond_vite() (+2 more)

### Community 76 - "import_osm.py"
Cohesion: 0.08
Nodes (24): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), safe_cell() (+16 more)

### Community 77 - "Dépendances du site"
Cohesion: 0.08
Nodes (30): dependencies, leaflet@^1.9.4, next@^15.5.29, qrcode-generator@2.0.4, react@^19.3.1, react-dom@^19.3.1, devDependencies, @playwright/test@^1.65.1 (+22 more)

### Community 78 - "outils.mjs"
Cohesion: 0.17
Nodes (16): classe(), FK_LABEL, ICI, liens(), OPS, SCHEMA, T, table() (+8 more)

### Community 79 - "Cahier des charges"
Cohesion: 0.09
Nodes (24): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Dépendances ML (torch CPU, transformers) pour recherche hybride, Redis facultatif pour limiteurs partagés, fakeredis en test, OpenStreetMap magasins (ODbL), Cahier des charges DALIL, Acteurs et parcours (automobiliste, mécanicien, magasin, administrateur), API REST /api/v1, Architecture : une API, trois moteurs, une base PostgreSQL/PostGIS/pgvector (+16 more)

### Community 80 - "test_securite.py"
Cohesion: 0.11
Nodes (23): cookie_client(), _enable_2fa(), _h(), push_user(), _register(), test_administration_exige_la_double_authentification_si_demandee(), test_ancien_jeton_echange_contre_le_cookie(), test_blocage_par_numero_apres_trop_d_echecs() (+15 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "Adresses (Nominatim) et tests d'inscription"
Cohesion: 0.18
Nodes (12): _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe(), test_journal_qui_a_fait_quoi(), test_l_administrateur_dalil_ne_touche_pas_a_l_equipe() (+4 more)

### Community 85 - "Captures d'écran (e2e)"
Cohesion: 0.12
Nodes (10): inscrire(), changed, newest(), SOURCES, stamp, ANDROID, env, out (+2 more)

### Community 86 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.09
Nodes (31): Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), RappelConso (Licence Ouverte Etalab), Exemples d'amorçage synthétiques du classifieur, Fiches de pannes DALIL (seed/faults.json) (+23 more)

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.22
Nodes (10): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+2 more)

### Community 88 - "@playwright/test"
Cohesion: 0.09
Nodes (12): rows, uniq, uniq, ADMIN_PHONE, communeOran(), makeCatalog(), OTP, PY_PATH (+4 more)

### Community 89 - "llm.py"
Cohesion: 0.08
Nodes (18): AnthropicProvider, build_user_message(), _CallBudget, clean_explanation(), get_llm(), LLMProvider, OpenAICompatProvider, _parse_json() (+10 more)

### Community 90 - "test_serie3.py"
Cohesion: 0.05
Nodes (37): MediaBlob, client_ip(), _trusted_proxy(), clean_jpeg(), DbStorage, Storage, _csv(), jpeg() (+29 more)

### Community 91 - "Rappels constructeurs"
Cohesion: 0.28
Nodes (10): brand_key(), car_identity(), for_car(), _generation_after(), index(), _index(), norm(), _siblings() (+2 more)

### Community 92 - "translation.py"
Cohesion: 0.07
Nodes (19): arabic_content(), security_layer(), unexpected_error(), _days(), localize(), _long_phrases(), _lower(), table() (+11 more)

### Community 93 - "api"
Cohesion: 0.06
Nodes (54): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+46 more)

### Community 94 - "evaluate.py"
Cohesion: 0.38
Nodes (17): Cas de démonstration (demo_cases), Jeu dev synthétique (dev_fr_synthetique), Variante A : TF-IDF + régression logistique, Variante C : recherche + modèle de langage, Variante D : chaîne complète, Premier banc, Hors sujet jugé sur le domaine, Seuil 0,12 (+9 more)

### Community 95 - "darija.py"
Cohesion: 0.13
Nodes (15): _ar_word(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), extract_dtc(), strip_accents(), test_diagnostic_en_darija() (+7 more)

### Community 96 - "production_problems"
Cohesion: 0.32
Nodes (6): production_problems(), Settings, decrypt_secret(), test_cle_de_la_double_authentification_separee(), test_reglages_de_production_exigent_la_securite(), test_reglages_de_production_refuses()

### Community 97 - "run_diagnosis"
Cohesion: 0.12
Nodes (16): DiagnosisInput, informative_words(), _references(), run_diagnosis(), _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index(), test_arabe_incompris_message_clair(), test_demo_case() (+8 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 100 - "vehicle_papers.py"
Cohesion: 0.21
Nodes (8): alerts(), papers(), vehicle_booklet(), alerts(), current(), doc_out(), history(), status()

### Community 101 - "Maintenance.tsx"
Cohesion: 0.19
Nodes (15): ContactedShop, da(), day(), Draft, History, Item, km(), Maintenance() (+7 more)

### Community 102 - "choisirCommune"
Cohesion: 0.11
Nodes (12): RFC-6238, inscrire(), Utterance, DB, inscrire(), uniq, choisirCommune(), inscrire() (+4 more)

### Community 103 - "KnowledgeChunk"
Cohesion: 0.14
Nodes (10): KnowledgeChunk, test_rechargement_des_referentiels_garde_les_identifiants(), test_vecteurs_des_fiches_manquants_recalcules(), 0. Vue d'ensemble, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours (+2 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "hybrid"
Cohesion: 0.21
Nodes (5): FakeEmbedder, FakeReranker, hybrid(), encode_query(), _vec()

### Community 106 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (4): construire_schema(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 107 - "Tests entretien (2)"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 108 - "test_pleins.py"
Cohesion: 0.22
Nodes (9): _car(), _d(), _f(), test_hausse_anormale(), test_phrase_de_hausse_comprise_par_le_diagnostic(), test_plein_a_plein_avec_plein_partiel(), test_pleins_non_transmis_a_la_revente(), test_pleins_par_l_api() (+1 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "Plan côté magasin"
Cohesion: 0.26
Nodes (12): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+4 more)

### Community 113 - "pytest"
Cohesion: 0.18
Nodes (11): text_is_dangerous(), _h(), _register(), test_changer_son_mot_de_passe_et_reinitialisation_par_l_administrateur(), test_compte_supprime_libere_le_numero(), test_inscription_puis_connexion(), test_inscription_refusee(), test_matricule_unique_dans_la_base_et_entre_ses_propres_voitures() (+3 more)

### Community 114 - "Skill « ajouter-source-donnees »"
Cohesion: 0.18
Nodes (8): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Module de collecte collect(ctx) -> Iterator[Record], rejouable, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`), Modèle de données (tables shops, products, faults, knowledge_chunks…)

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "Bruits au diagnostic"
Cohesion: 0.33
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "Entraînement des sons"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 120 - "owned_job"
Cohesion: 0.33
Nodes (5): 1. Cœur : diagnostic, pièces, véhicules, magasins, 2. Compte client : voitures, carnet, papiers, pleins, sons, revente, dossiers des mécaniciens, 3. Magasin : gérance, équipe, revendication, avis, catalogue, pièces mises de côté, DALIL : modèle conceptuel des données (MCD, Merise), Règles de gestion principales

### Community 121 - "garages.py"
Cohesion: 0.27
Nodes (7): family_of(), match(), recommend(), roadside(), specialty_names(), _garage(), test_garages_classes_par_specialite_et_proximite()

### Community 123 - "DALIL : modèle physique des données (MPD)"
Cohesion: 0.25
Nodes (7): 1. Comptes, géographie, sécurité et notifications, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, Choix physiques, DALIL : modèle physique des données (MPD)

### Community 124 - "Jeux de test (data/test)"
Cohesion: 0.29
Nodes (6): Jeux de test (data/test), Audit d'écriture d'Oran (darija, SMS) et son contrôle, 20 cas de démonstration (critère de l'étape 8), Jeu de réglage dev_fr_synthetique (55 cas), Jeu de test L'Argus privé (104 vrais cas), Jeu de test figé d'Oran (200 cas réels annotés par des mécaniciens)

### Community 125 - "Production : durcissement des conteneurs"
Cohesion: 0.20
Nodes (10): cap_drop, depends_on, read_only, restart, security_opt, tmpfs, volumes, condition (+2 more)

### Community 126 - "Son du moteur et vecteurs (2) (2)"
Cohesion: 0.27
Nodes (5): build(), __init__(), lin(), main(), read()

### Community 127 - "Icônes Android"
Cohesion: 0.22
Nodes (6): DENSITIES, png(), require, RES, sharp, symbol

### Community 128 - "compte.spec.ts"
Cohesion: 0.33
Nodes (3): inscrire(), phone(), uniq()

### Community 129 - "Production : service"
Cohesion: 0.22
Nodes (9): build, environment, restart, security_opt, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+1 more)

### Community 130 - "Icônes du site"
Cohesion: 0.22
Nodes (4): favicons, out, PUB, symbolInner

### Community 131 - "DALIL : modèle organisationnel des traitements (MOT, Merise)"
Cohesion: 0.29
Nodes (6): 1. Diagnostic et recherche de pièce, 2. Inscription et validation d'un magasin, 3. Demande de pièce diffusée aux magasins, 4. Pièce mise de côté, 5. Deuxième avis d'un mécanicien, DALIL : modèle organisationnel des traitements (MOT, Merise)

### Community 132 - "docker-compose de production"
Cohesion: 0.25
Nodes (7): services, volumes, cache, caddy_config, caddy_data, pgdata, uploads

### Community 133 - "Production : base"
Cohesion: 0.25
Nodes (8): depends_on, environment, image, ports, restart, volumes, DALIL_DOMAIN, caddy

### Community 134 - "Fiche téléphone (e2e)"
Cohesion: 0.25
Nodes (3): constats, mesures, report

### Community 137 - "PlateReport"
Cohesion: 0.33
Nodes (3): PlateReport, resolve_report(), admin_plate_reports()

### Community 138 - "Production : site"
Cohesion: 0.33
Nodes (7): build, DALIL_API_INTERNAL, NEXT_PUBLIC_API_URL, WITH_ML, args, context, build

### Community 139 - "Production : web"
Cohesion: 0.29
Nodes (7): web, cap_drop, depends_on, read_only, restart, security_opt, tmpfs

### Community 140 - "Dossier du mémoire"
Cohesion: 0.50
Nodes (3): Dossier du mémoire, Les diagrammes, Régénérer (après une migration ou un changement)

### Community 141 - "Installer DALIL sur un nouveau PC"
Cohesion: 0.33
Nodes (6): Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 151 - "Base de données et notifications push (2)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

## Knowledge Gaps
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `deploy/docker-compose.prod.yml avec Caddy (https)`, `Refus de démarrer avec des réglages de développement`, `Sécurité Supabase (RLS, aucun droit pour anon/authenticated)` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1375 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `models.py` to `UserVehicle`, `auth.py`, `Équipe du magasin et pièces mises de côté (2)`, `Shop`, `Demandes, garages et dépannage (site) (2)`, `Équipe du magasin et pièces mises de côté`, `test_avis_prix.py`, `numpy`, `Voyants et chaîne de diagnostic`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `Recommandation des magasins (2)`, `Base`, `recommendation.py`, `expenses.py`, `llm.py`, `test_serie3.py`, `Rappels constructeurs`, `vehicle_papers.py`, `Plan côté magasin`, `Bruits au diagnostic`, `garages.py`?**
  _High betweenness centrality (0.186) - this node is a cross-community bridge._
- **Are the 186 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 186 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `deploy/docker-compose.prod.yml avec Caddy (https)` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Tableau de bord voiture (entretien, pleins, prix)` be split into smaller, more focused modules?**
  _Cohesion score 0.06246799795186892 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `json` to `Base`, `Démonstration de soutenance (5 minutes)`, `Pipeline de données : traduction et chargement (2)`, `Jeu de test d'Oran`, `second_opinion.py`, `Jeu d'entraînement commun`, `import_osm.py`, `Installer DALIL sur un nouveau PC`, `auth.py`, `evaluate.py`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `Sécurité de DALIL (docs)`, `Loading`, `Son du moteur et vecteurs (2) (2)`, `Suivi du projet (SUIVI.md)`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09216255442670537 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `Tableau de bord voiture (entretien, pleins, prix)`, `app/page.tsx`, `Maintenance.tsx`, `magasins/[id]/page.tsx`, `Inscription et espace magasin (site)`, `api.ts`, `Écran du son moteur`, `Affiche QR et équipe (site)`, `Demandes, garages et dépannage (site) (2)`, `Loading`, `api`, `Papers.tsx`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._