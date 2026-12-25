# Graph Report - DALIL  (2026-12-25)

## Corpus Check
- 552 files · ~584,241 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 63 file(s) not represented in the graph (top: .ipynb 18, (none) 12, .jsonl 4)

## Summary
- 4660 nodes · 13510 edges · 171 communities (146 shown, 25 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1260 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3e3ad523`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- locale
- account.py
- services/push.py
- re
- Pipeline de données : traduction et chargement (2)
- shops.py
- test_deux_niveaux.py
- Pipeline : outils communs
- schemas.py
- second_opinion.py
- Recherche dense (index de vecteurs)
- test_retrieval_hybride.py
- admin/page.tsx
- UserVehicle
- telecharger_sons.py
- public.py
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
- _owned_shop
- Suivi du projet (SUIVI.md)
- professeur.py
- Source Techniconnexion
- normalize
- classifier.py
- Source L'Argus
- Administration : signalements et journal
- diagrammes.mjs
- construire_deck.js
- Règle hors sujet et audits d'Oran (résultats)
- Équipe du magasin et pièces mises de côté
- models.py
- t
- Intégration continue (ci.yml)
- admin_shop_create
- csv
- test_corrections_audit_3.py
- Plan référentiel et données
- app/page.tsx
- numpy
- Forums et Techniconnexion (résultats)
- main.py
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
- Shop
- Démonstration de soutenance (5 minutes)
- test_models.py
- team.py
- Application Android (Capacitor)
- train_baseline.py
- Blocage après échecs (FailureLock)
- imports.py
- Tests de la chaîne LLM
- Jeu d'entraînement commun
- evaluer_eleve.py
- main_tpu
- preparer_anglais.py
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- load_classifier
- fiche-telephone.spec.ts
- Registre des sources de données (data/SOURCES.md)
- Essais à Oran (protocole)
- @playwright/test
- llm.py
- media.py
- login
- translation.py
- generer_word.py
- evaluate.py
- normalize
- main
- run_diagnosis
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- WilayaFilter
- test_corrections_audit_2.py
- test_notes_avis.py
- shop_stats.py
- Lecture d'archives en flux
- arabic_content
- generer_mld_mpd.py
- test_entretien.py
- kaggle_run.py
- moteur.js
- Plan côté magasin
- Parcours e2e
- Tests Android
- pytest
- Skill « ajouter-source-donnees »
- Sauvegardes chiffrées
- Dependabot
- get_settings
- DALIL : diagrammes de cas d'utilisation (UML)
- Application Android DALIL (Capacitor)
- Rapport du pipeline de données (étape 6)
- security.py
- DALIL : modèle physique des données (MPD)
- Audit complet de DALIL (24/12/2026)
- Production : durcissement des conteneurs
- Son du moteur et vecteurs (2) (2)
- Icônes Android
- load_vectors.py
- Production : service
- @playwright/test
- DALIL : modèle organisationnel des traitements (MOT, Merise)
- docker-compose de production
- Production : base
- price_history.py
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
- Production : contrôles de santé
- main
- Fiche source Forum L'Argus (accord déclaré, français)
- test_professeur_eleve.py
- En-têtes de sécurité du site
- Relecture L'Argus (résultats)
- Plan de réalisation en 12 étapes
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
4. `Shop` - 152 edges
5. `get_settings()` - 120 edges
6. `PartCategory` - 108 edges
7. `VehicleVariant` - 87 edges
8. `login()` - 78 edges
9. `UserVehicle` - 77 edges
10. `run_diagnosis()` - 66 edges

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

## Communities (171 total, 25 thin omitted)

### Community 0 - "locale"
Cohesion: 0.08
Nodes (44): Booklet, BookletPage(), day(), Visit, History(), Answer, MyRequests(), Req (+36 more)

### Community 1 - "account.py"
Cohesion: 0.04
Nodes (90): today_algiers(), PlateReport, UserVehicle, VehicleDocument, VehicleTransfer, alerts(), _check(), _check_past() (+82 more)

### Community 2 - "services/push.py"
Cohesion: 0.07
Nodes (17): send(), EndpointIn, Keys, push_config(), push_subscribe(), push_test(), push_unsubscribe(), SubscriptionIn (+9 more)

### Community 3 - "re"
Cohesion: 0.08
Nodes (27): _table(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), clean_name() (+19 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.08
Nodes (36): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), dump(), export_training(), LicenseError, load_source() (+28 more)

### Community 5 - "shops.py"
Cohesion: 0.06
Nodes (42): _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties(), garages_recommend(), geocode() (+34 more)

### Community 6 - "test_deux_niveaux.py"
Cohesion: 0.16
Nodes (6): FamilyRerankedClassifier, FaultClassifier, _EncodeurFamilles, test_alpha_nul_rend_le_classifieur_de_base(), test_la_famille_fait_remonter_la_bonne_panne_et_somme_un(), test_modele_de_familles_encodeur()

### Community 7 - "Pipeline : outils communs"
Cohesion: 0.09
Nodes (38): client(), download(), get_json(), Record, collectors(), collect(), Context, SourceSpec (+30 more)

### Community 8 - "schemas.py"
Cohesion: 0.06
Nodes (36): AnswersRequest, check_password(), _clean_name(), ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso() (+28 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.10
Nodes (22): scrub(), Fault, SecondOpinion, verified_garage(), AnswerIn, _clean(), opinion_answer(), opinion_ask() (+14 more)

### Community 10 - "Recherche dense (index de vecteurs)"
Cohesion: 0.07
Nodes (13): warmup(), Embedder, get_embedder(), get_reranker(), _load(), preimport(), Reranker, DenseIndex (+5 more)

### Community 11 - "test_retrieval_hybride.py"
Cohesion: 0.10
Nodes (14): get_index(), _diag(), FakeEmbedder, FakeReranker, hybrid(), test_garde_fou_vectoriel_absent_en_mode_mots_cles(), test_garde_fou_vectoriel_du_domaine(), encode_query() (+6 more)

### Community 12 - "admin/page.tsx"
Cohesion: 0.11
Nodes (20): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+12 more)

### Community 13 - "UserVehicle"
Cohesion: 0.12
Nodes (17): FuelFill, check_order(), fill_out(), fills(), rise(), segments(), status(), summary() (+9 more)

### Community 14 - "telecharger_sons.py"
Cohesion: 0.20
Nodes (13): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+5 more)

### Community 15 - "public.py"
Cohesion: 0.06
Nodes (52): Brand, Commune, DtcCode, DtcPart, FaultPart, Model, PartReference, ShopCategory (+44 more)

### Community 16 - "Tests de l'API"
Cohesion: 0.06
Nodes (33): cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets(), test_import_excel_500_lignes(), test_magasins_demo_marques() (+25 more)

### Community 17 - "Inscription et espace magasin (site)"
Cohesion: 0.10
Nodes (31): FieldForm(), submit(), cleanOpening(), DEFAULT_OPENING, HoursPicker(), Opening, WEEK, PinMap() (+23 more)

### Community 18 - "pathlib"
Cohesion: 0.08
Nodes (29): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text(), is_val() (+21 more)

### Community 19 - "auth.py"
Cohesion: 0.09
Nodes (34): OtpCode, AccountDelete, change_password(), _issue(), login(), logout(), logout_all(), me() (+26 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.12
Nodes (22): Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), DenseIndex.ensure_reference (vecteurs des fiches recalculés) (+14 more)

### Community 22 - "json"
Cohesion: 0.07
Nodes (31): _generateur(), test_schema_du_memoire_a_jour(), _rows(), test_intervalle_wilson(), test_separateur_unicode_dans_un_texte(), test_tirage_stratifie_et_mesure(), Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Forum L'Argus (données sur déclaration d'accord) (+23 more)

### Community 23 - "t"
Cohesion: 0.08
Nodes (45): Cause, DiagnosisFeedback(), chooseOther(), send(), DiagnosticResult(), answer(), Family, Part (+37 more)

### Community 24 - "titled.ts"
Cohesion: 0.07
Nodes (15): generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata, generateMetadata (+7 more)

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
Cohesion: 0.18
Nodes (37): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+29 more)

### Community 29 - "api.ts"
Cohesion: 0.11
Nodes (28): Login(), go(), submit(), LoginPage(), PasswordInput(), Saved, errText(), Saved (+20 more)

### Community 30 - "_owned_shop"
Cohesion: 0.09
Nodes (23): _mark_observed(), _own_product(), _owned_shop(), part_request_photo(), part_request_photo_delete(), part_request_respond(), product_create(), product_delete() (+15 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (29): DALIL en ligne (tunnel Cloudflare), Recherche hybride (Qwen3-Embedding + bge-reranker), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Compte client et voitures au matricule unique, Défaut : reclassement non chargé au démarrage (corrigé) (+21 more)

### Community 32 - "professeur.py"
Cohesion: 0.16
Nodes (11): charger_lignes(), consignes(), installer_llama(), lancer_serveur(), lire_pieces(), main(), passer(), poster() (+3 more)

### Community 33 - "Source Techniconnexion"
Cohesion: 0.08
Nodes (20): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+12 more)

### Community 34 - "normalize"
Cohesion: 0.15
Nodes (9): extract_dtc(), normalize(), strip_accents(), non_fault_question(), _part_words(), about_another_object(), fault_scores(), plain() (+1 more)

### Community 35 - "classifier.py"
Cohesion: 0.17
Nodes (8): blend(), BlendedClassifier, fiche_examples(), get_classifier(), load_examples(), part_proba(), train_baseline(), seed_rows()

### Community 36 - "Source L'Argus"
Cohesion: 0.11
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 37 - "Administration : signalements et journal"
Cohesion: 0.08
Nodes (21): MechanicJob, _date(), _fill(), _job(), job_create(), job_delete(), job_get(), job_out() (+13 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (20): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+12 more)

### Community 39 - "construire_deck.js"
Cohesion: 0.12
Nodes (12): fs, icon(), md, path, pptxgen, RDS, React, ROOT (+4 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "Équipe du magasin et pièces mises de côté"
Cohesion: 0.14
Nodes (11): hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action(), shop_holds(), _aware(), local_time() (+3 more)

### Community 42 - "models.py"
Cohesion: 0.05
Nodes (67): Base, _clear_user(), main(), purge(), run(), _variant(), AdminAction, ContactEvent (+59 more)

### Community 43 - "t"
Cohesion: 0.07
Nodes (56): Account(), remove(), AccountPage(), CarDash(), CarForm(), report(), save(), Cars() (+48 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "admin_shop_create"
Cohesion: 0.19
Nodes (10): admin_claim(), admin_import(), admin_merge(), admin_plate_report_resolve(), admin_refs_import(), admin_reject(), admin_reset_password(), admin_shop_create() (+2 more)

### Community 46 - "csv"
Cohesion: 0.09
Nodes (22): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), Ouedkniss : annonces anonymisées, agrégats seulement, aimechanic(), audioset(), cardiag() (+14 more)

### Community 47 - "test_corrections_audit_3.py"
Cohesion: 0.07
Nodes (29): _ar_word(), fix_typos(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), unknown_code(), localize() (+21 more)

### Community 48 - "Plan référentiel et données"
Cohesion: 0.21
Nodes (14): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+6 more)

### Community 49 - "app/page.tsx"
Cohesion: 0.10
Nodes (28): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+20 more)

### Community 50 - "numpy"
Cohesion: 0.05
Nodes (49): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+41 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "main.py"
Cohesion: 0.04
Nodes (40): get_db(), make_engine(), health(), start_warmup(), NotificationSent, PushSubscription, _bucket(), main() (+32 more)

### Community 53 - "routers/ratings.py"
Cohesion: 0.09
Nodes (20): admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_put(), rating_reply(), rating_report(), RatingIn (+12 more)

### Community 54 - "Voyants et chaîne de diagnostic"
Cohesion: 0.08
Nodes (20): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), _normalized() (+12 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.23
Nodes (3): CLAUDE.md : consignes pour Claude Code, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), GRAPH_REPORT.md

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.11
Nodes (23): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+15 more)

### Community 58 - "Génération des carnets Kaggle"
Cohesion: 0.11
Nodes (14): eleve(), main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement (+6 more)

### Community 59 - "SecurityEvent"
Cohesion: 0.11
Nodes (16): RevokedToken, SecurityEvent, current_user_optional(), _maybe_alert(), purge_security_data(), revoke(), test_conservation_du_journal_limitee(), test_journal_de_securite_et_alertes() (+8 more)

### Community 60 - "occasion/page.tsx"
Cohesion: 0.06
Nodes (39): day(), JobPage(), patch(), remove(), MechanicPage(), NewJob(), save(), Check (+31 more)

### Community 61 - "models.py"
Cohesion: 0.03
Nodes (33): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+25 more)

### Community 62 - "preparer_space.py"
Cohesion: 0.22
Nodes (9): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+1 more)

### Community 63 - "Papers.tsx"
Cohesion: 0.14
Nodes (20): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+12 more)

### Community 64 - "Shop"
Cohesion: 0.08
Nodes (26): Shop, admin_security(), admin_shops(), admin_stale(), admin_verification(), _open_status(), _copy_card(), _dedupe() (+18 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.15
Nodes (14): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Pas à pas du jour de mise en ligne (+6 more)

### Community 66 - "test_models.py"
Cohesion: 0.19
Nodes (7): build_pipeline(), _maps(), test_carnets_kaggle_a_jour_et_valides(), test_chaine_avec_classifieur_de_pieces(), test_chargement_avec_cible(), test_jeu_d_affinage(), test_pieces_vers_pannes()

### Community 67 - "team.py"
Cohesion: 0.11
Nodes (21): ShopMember, User, garage_of(), mechanic(), part_request_inbox(), _member(), _member_out(), MemberIn (+13 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.10
Nodes (23): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+15 more)

### Community 69 - "train_baseline.py"
Cohesion: 0.24
Nodes (6): corpus_examples(), evaluate(), fault_to_part(), main(), relabel(), train_on_set()

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.08
Nodes (14): device_id(), FailureLock, _https(), RateLimiter, redis_client(), set_session_cookie(), _Req, test_limite_par_appareil_et_plafond_par_adresse() (+6 more)

### Community 71 - "imports.py"
Cohesion: 0.06
Nodes (33): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), is_landline() (+25 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.14
Nodes (16): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+8 more)

### Community 73 - "Jeu d'entraînement commun"
Cohesion: 0.07
Nodes (28): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), Application Android Capacitor, Commandes du projet, _as_list(), _first() (+20 more)

### Community 74 - "evaluer_eleve.py"
Cohesion: 0.27
Nodes (7): assembler(), main(), pieces_principales(), afficher(), jeux(), main(), mesure()

### Community 75 - "main_tpu"
Cohesion: 0.29
Nodes (5): installer_vllm(), lancer_vllm(), main_tpu(), ProfesseurTPU, tpu_present()

### Community 76 - "preparer_anglais.py"
Cohesion: 0.29
Nodes (5): deja_vus(), main(), nhtsa(), par_priorite(), pieces_citees()

### Community 77 - "Dépendances du site"
Cohesion: 0.10
Nodes (23): devDependencies, @playwright/test@^1.65.1, @types/leaflet@^1.9.22, @types/node@^26.6.6, @types/react@^19.3.0, @types/react-dom@^19.3.0, typescript@^5.9.3, typescript (+15 more)

### Community 78 - "outils.mjs"
Cohesion: 0.17
Nodes (16): classe(), FK_LABEL, ICI, liens(), OPS, SCHEMA, T, table() (+8 more)

### Community 79 - "Cahier des charges"
Cohesion: 0.12
Nodes (16): Dépendances ML (torch CPU, transformers) pour recherche hybride, Cahier des charges DALIL, Acteurs et parcours (automobiliste, mécanicien, magasin, administrateur), API REST /api/v1, Architecture : une API, trois moteurs, une base PostgreSQL/PostGIS/pgvector, Chaîne de diagnostic (normalisation, recherche, classification, synthèse), Entraîner sans carte graphique (Kaggle, Colab), Exigences non fonctionnelles (mobile 360 px, réseau faible, sécurité, coût) (+8 more)

### Community 80 - "test_securite.py"
Cohesion: 0.06
Nodes (41): main(), production_problems(), Settings, decrypt_secret(), encrypt_secret(), _fernet(), totp_code(), totp_match() (+33 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "load_classifier"
Cohesion: 0.28
Nodes (3): load_classifier(), OnnxEncoderClassifier, test_chargement_du_fichier()

### Community 85 - "fiche-telephone.spec.ts"
Cohesion: 0.08
Nodes (14): rows, uniq, constats, mesures, report, changed, newest(), SOURCES (+6 more)

### Community 86 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.11
Nodes (17): Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), RappelConso (Licence Ouverte Etalab), Exemples d'amorçage synthétiques du classifieur, Fiches de pannes DALIL (seed/faults.json), Forum L'Argus pannes (accord déclaré), Magasins de démonstration fictifs (is_demo), NHTSA plaintes et rappels (domaine public US) (+9 more)

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.22
Nodes (10): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+2 more)

### Community 88 - "@playwright/test"
Cohesion: 0.08
Nodes (21): inscrire(), Utterance, uniq, DB, inscrire(), uniq, inscrire(), phone() (+13 more)

### Community 89 - "llm.py"
Cohesion: 0.09
Nodes (17): AnthropicProvider, build_user_message(), _CallBudget, clean_explanation(), get_llm(), LLMProvider, OpenAICompatProvider, _parse_json() (+9 more)

### Community 90 - "media.py"
Cohesion: 0.13
Nodes (4): clean_jpeg(), DbStorage, Storage, test_erreur_imprevue_sans_details_techniques()

### Community 91 - "login"
Cohesion: 0.05
Nodes (60): KnowledgeChunk, MediaBlob, family_of(), match(), recommend(), roadside(), specialty_names(), brand_key() (+52 more)

### Community 92 - "translation.py"
Cohesion: 0.10
Nodes (16): _clock(), _days(), _long_phrases(), _lower(), _range(), table(), translate(), _vend() (+8 more)

### Community 93 - "generer_word.py"
Cohesion: 0.36
Nodes (4): convertir(), en_ligne(), main(), taille_png()

### Community 94 - "evaluate.py"
Cohesion: 0.38
Nodes (17): Cas de démonstration (demo_cases), Jeu dev synthétique (dev_fr_synthetique), Variante A : TF-IDF + régression logistique, Variante C : recherche + modèle de langage, Variante D : chaîne complète, Premier banc, Hors sujet jugé sur le domaine, Seuil 0,12 (+9 more)

### Community 95 - "normalize"
Cohesion: 0.16
Nodes (12): _any(), cleared_systems(), danger_kind(), _gap(), _plain(), text_is_dangerous(), _without_benign(), test_danger_alerte() (+4 more)

### Community 96 - "main"
Cohesion: 0.40
Nodes (5): test_banc_evaluation(), load_cases(), main(), ranked_parts(), run()

### Community 97 - "run_diagnosis"
Cohesion: 0.08
Nodes (20): _defer(), diagnosis(), diagnosis_answers(), _refine(), _save(), DiagnosisInput, informative_words(), _references() (+12 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 101 - "test_corrections_audit_2.py"
Cohesion: 0.16
Nodes (17): same_address(), _car(), _import(), _new_shop(), _owner(), test_client_reconnu_par_son_appareil(), test_elements_inconnus_jamais_d_erreur_500(), test_empreintes() (+9 more)

### Community 102 - "test_notes_avis.py"
Cohesion: 0.10
Nodes (34): verified_stats(), freshness(), haversine_km(), proximity(), rank(), rated(), recommend(), reliability() (+26 more)

### Community 103 - "shop_stats.py"
Cohesion: 0.19
Nodes (13): SearchEvent, ShopEvent, category_lineage(), _aware(), demand_near(), fast_reply(), _period(), record() (+5 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "arabic_content"
Cohesion: 0.13
Nodes (7): arabic_content(), broken_link(), impossible_value(), _invalid(), security_layer(), unexpected_error(), wants_arabic()

### Community 106 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (5): construire_schema(), ecrire_mpd_sql(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 107 - "test_entretien.py"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 108 - "kaggle_run.py"
Cohesion: 0.26
Nodes (14): cmd_adapter(), cmd_dataset(), cmd_dataset_camembert(), cmd_dataset_discussions(), cmd_dataset_eleve(), cmd_dataset_sons(), cmd_output(), cmd_push() (+6 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "Plan côté magasin"
Cohesion: 0.23
Nodes (13): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+5 more)

### Community 113 - "pytest"
Cohesion: 0.05
Nodes (41): Geocoder, _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien(), test_import_de_500_lignes_sans_erreur(), test_photo_de_la_devanture() (+33 more)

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
Cohesion: 0.09
Nodes (19): get_settings(), require_role(), dep(), fault_scores(), for_diagnosis(), HeardSound, parse(), phrases() (+11 more)

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "Application Android DALIL (Capacitor)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

### Community 120 - "Rapport du pipeline de données (étape 6)"
Cohesion: 0.19
Nodes (13): Module de collecte collect(ctx) -> Iterator[Record], rejouable, Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`), DVSA MOT Royaume-Uni (OGL v3), A priori par véhicule : taux d'échec par modèle, tranche de kilométrage et famille, Fiche source NHTSA plaintes (domaine public US) (+5 more)

### Community 121 - "security.py"
Cohesion: 0.07
Nodes (17): vehicle_request(), _backup_hash(), _bare_phone(), client_hash(), client_ip(), ConsoleSms, current_claims(), decode_token() (+9 more)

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

### Community 128 - "load_vectors.py"
Cohesion: 0.43
Nodes (5): check_ids(), check_queries(), fill_db(), install(), main()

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

### Community 134 - "price_history.py"
Cohesion: 0.14
Nodes (12): _aware(), lowest(), _month_ends(), _points(), _record_prices(), _state(), summary(), state_at() (+4 more)

### Community 137 - "Loading"
Cohesion: 0.07
Nodes (36): Poster(), PosterPage(), Qr(), Shop, display, metadata, RootLayout(), viewport (+28 more)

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
Cohesion: 0.07
Nodes (23): export(), main(), principal_faults(), PartCategory, CatalogIndex, resolve_category(), resolve_variants(), search_categories() (+15 more)

### Community 144 - "Le marché automobile algérien (étude)"
Cohesion: 0.20
Nodes (11): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+3 more)

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 147 - "main"
Cohesion: 0.15
Nodes (10): adapter(), exporter(), __init__(), lire(), lots_par_longueur(), main(), haut(), mesurer() (+2 more)

### Community 148 - "Fiche source Forum L'Argus (accord déclaré, français)"
Cohesion: 0.24
Nodes (10): Fiche source Forum L'Argus (accord déclaré, français), Anonymisation des forums (auteurs, e-mails, liens, téléphones), Niveaux de confiance d'étiquette label_quality (solution, auteur, reponses, question), Forum Techniconnexion (accord déclaré, robots.txt ai-train=no), Réduction du bruit (citations blockquote, mentions du forum, clôtures de modérateurs), Jeux de test (data/test), Audit d'écriture d'Oran (darija, SMS) et son contrôle, 20 cas de démonstration (critère de l'étape 8) (+2 more)

### Community 152 - "test_professeur_eleve.py"
Cohesion: 0.18
Nodes (4): avis(), test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(), test_melange_des_classifieurs(), test_reponse_souple_et_accord_des_professeurs()

### Community 158 - "Plan de réalisation en 12 étapes"
Cohesion: 0.29
Nodes (6): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Redis facultatif pour limiteurs partagés, fakeredis en test, Plan de réalisation en 12 étapes, README de DALIL, Démarrage (DEMARRER-DALIL.bat, manuel, Docker), État par étape (section 11)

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
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `Sécurité Supabase (RLS, aucun droit pour anon/authenticated)`, `Fiche du Space Hugging Face « DALIL API » (Docker, port 7860)`, `Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1534 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `main.py` to `llm.py`, `account.py`, `Shop`, `react`, `price_history.py`, `test_notes_avis.py`, `shop_stats.py`, `UserVehicle`, `Plan côté magasin`, `numpy`, `get_settings`, `Voyants et chaîne de diagnostic`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `security.py`, `media.py`, `login`?**
  _High betweenness centrality (0.177) - this node is a cross-community bridge._
- **Are the 190 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 190 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `Sécurité Supabase (RLS, aucun droit pour anon/authenticated)` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `locale` be split into smaller, more focused modules?**
  _Cohesion score 0.07607843137254902 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `Jeu d'entraînement commun` to `Démonstration de soutenance (5 minutes)`, `Installer DALIL sur un nouveau PC`, `re`, `Pipeline de données : traduction et chargement (2)`, `train_baseline.py`, `imports.py`, `Loading`, `models.py`, `PartCategory`, `pathlib`, `evaluate.py`, `json`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `security.py`, `Sécurité de DALIL (docs)`, `Son du moteur et vecteurs (2) (2)`, `Suivi du projet (SUIVI.md)`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 86 inferred relationships involving `Shop` (e.g. with `contacted_shops()` and `_fill_visit()`) actually correct?**
  _`Shop` has 86 INFERRED edges - model-reasoned connections that need verification._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.037905193447194147 - nodes in this community are weakly interconnected._