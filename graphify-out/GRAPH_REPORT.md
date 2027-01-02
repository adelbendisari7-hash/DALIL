# Graph Report - DALIL  (2027-01-02)

## Corpus Check
- 565 files · ~608,812 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 73 file(s) not represented in the graph (top: .ipynb 28, (none) 12, .jsonl 4)

## Summary
- 4833 nodes · 13837 edges · 204 communities (169 shown, 35 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1237 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e1b1ba62`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- locale
- account.py
- main.py
- test_corrections_audit_2.py
- Pipeline de données : traduction et chargement (2)
- shops.py
- json
- common.py
- field_validator
- second_opinion.py
- schemas.py
- import_osm.py
- t
- re
- telecharger_sons.py
- team.py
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
- numpy
- verifier_causes.py
- Suivi du projet (SUIVI.md)
- professeur.py
- login
- darija.py
- i18n.ts
- test_retours.py
- PartRequest
- diagrammes.mjs
- construire_deck.js
- Règle hors sujet et audits d'Oran (résultats)
- test_deux_niveaux.py
- recalls.py
- t
- Intégration continue (ci.yml)
- export_retours.py
- UserVehicle
- test_avis_mecanicien.py
- test_professeur_eleve.py
- app/page.tsx
- sound.py
- Forums et Techniconnexion (résultats)
- test_notifications.py
- entrainer_sons.py
- pathlib
- Écran du son moteur
- Consignes du projet (CLAUDE.md)
- Sécurité de DALIL (docs)
- Étape 7 sur Kaggle : traduction et entraînement
- test_corrections_audit.py
- occasion/page.tsx
- models.py
- preparer_space.py
- Registre des sources de données (data/SOURCES.md)
- Session
- Démonstration de soutenance (5 minutes)
- sounds.py
- ShopRating
- Application Android (Capacitor)
- seed.py
- Blocage après échecs (FailureLock)
- admin.py
- Tests de la chaîne LLM
- test_professeur_eleve.py
- Étape 8 : plan de la chaîne de diagnostic
- DenseIndex
- VehicleVariant
- Dépendances du site
- outils.mjs
- Cahier des charges
- test_securite.py
- Production : variables d'environnement
- Configuration TypeScript
- Vidéo commerciale DALIL : brief, scénarios et prompts
- sys
- fiche-telephone.spec.ts
- DALIL : modèle conceptuel des données (MCD, Merise)
- Essais à Oran (protocole)
- @playwright/test
- get_settings
- test_serie3.py
- Plan : référentiel des véhicules et nouveaux jeux de données
- translation.py
- sys
- imports.py
- safety.py
- csv
- PartHold
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- demo_soutenance.py
- assembler_melange.py
- services/ratings.py
- shop_stats.py
- Lecture d'archives en flux
- test_espace_magasin.py
- main_tpu
- schedule
- kaggle_run.py
- moteur.js
- today_algiers
- Parcours e2e
- Tests Android
- pytest
- test_notes_avis.py
- Sauvegardes chiffrées
- Dependabot
- collections
- DALIL : diagrammes de cas d'utilisation (UML)
- DALIL : diagrammes de classes (UML)
- Rapport du pipeline de données (étape 6)
- run
- production_problems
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
- Plan : côté magasin
- Activité Android
- Clés VAPID
- Loading
- Production : site
- Production : web
- Dossier du mémoire
- middleware.ts
- shop_team.py
- fuel.py
- exporter_sons_onnx.py
- shorten_query
- Production : contrôles de santé
- main
- vehicle_papers.py
- test_pleins.py
- test_occasion_saisons_carnet.py
- Product
- Fiche source Forum L'Argus (accord déclaré, français)
- En-têtes de sécurité du site
- run_diagnosis
- models.py
- securite.spec.ts
- Skill « ajouter-source-donnees »
- numpy
- me_delete
- load_classifier
- largus.py
- test_papiers.py
- Le marché automobile algérien (étude)
- generer_word.py
- PlateReport
- opinion_get
- generer_mld_mpd.py
- AnswerIn
- Plan de réalisation en 12 étapes
- _Text
- ConsoleSms
- Installer DALIL sur un nouveau PC
- Application Android DALIL (Capacitor)
- current_claims
- Durcissement du serveur
- Service worker
- Vérification des sauvegardes
- Évaluation avec LLM
- test_le_modele_ne_peut_pas_inventer_une_panne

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
- `1. Comptes, géographie, sécurité et notifications` --references--> `MediaBlob`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `1. Comptes, géographie, sécurité et notifications` --references--> `OtpCode`  [INFERRED]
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

## Communities (204 total, 35 thin omitted)

### Community 0 - "locale"
Cohesion: 0.11
Nodes (32): Booklet, BookletPage(), day(), Visit, History(), MyRequests(), ByKind, Data (+24 more)

### Community 1 - "account.py"
Cohesion: 0.11
Nodes (33): User, _check(), _commit(), contacted_shops(), diagnoses(), fuel_delete(), fuel_list(), maintenance_history() (+25 more)

### Community 2 - "main.py"
Cohesion: 0.06
Nodes (17): arabic_content(), broken_link(), health(), impossible_value(), _invalid(), security_layer(), start_warmup(), unexpected_error() (+9 more)

### Community 3 - "test_corrections_audit_2.py"
Cohesion: 0.16
Nodes (16): _price(), _import(), _new_shop(), _owner(), test_client_reconnu_par_son_appareil(), test_elements_inconnus_jamais_d_erreur_500(), test_entretien_selon_le_carburant(), test_fiche_magasin_valeurs_refusees_avec_un_message() (+8 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.07
Nodes (37): read_jsonl(), sha1(), write_jsonl(), chunk_rows(), dump(), export_training(), LicenseError, load_source() (+29 more)

### Community 5 - "shops.py"
Cohesion: 0.06
Nodes (56): admin_shop_create(), admin_shops(), _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties() (+48 more)

### Community 6 - "json"
Cohesion: 0.05
Nodes (39): build_pipeline(), fiche_examples(), load_examples(), train_baseline(), fault_scores(), _table(), seasons(), test_vibration_au_freinage_n_est_pas_un_equilibrage() (+31 more)

### Community 7 - "common.py"
Cohesion: 0.07
Nodes (35): client(), download(), get_json(), aggregate(), _band(), collect(), _n(), _pct() (+27 more)

### Community 8 - "field_validator"
Cohesion: 0.08
Nodes (11): _plate(), check_password(), _clean_name(), MePatch, normalize_plate(), RegisterIn, shop_name(), VehicleIn (+3 more)

### Community 9 - "second_opinion.py"
Cohesion: 0.16
Nodes (17): scrub(), DiagnosisSession, Fault, opinion_answer(), opinion_ask(), parts_to_faults(), answer(), _aware() (+9 more)

### Community 10 - "schemas.py"
Cohesion: 0.09
Nodes (26): AnswersRequest, ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, LoginIn, _open_status(), OtpRequest (+18 more)

### Community 11 - "import_osm.py"
Cohesion: 0.06
Nodes (29): km(), main(), nearest_commune(), prepare(), read_osm(), write_visit_list(), safe_cell(), test_injection_de_formules_dans_un_fichier_excel() (+21 more)

### Community 12 - "t"
Cohesion: 0.14
Nodes (25): ago(), Family, Named, Product, Reviews, Shop, ShopPage(), ShopReviews() (+17 more)

### Community 13 - "re"
Cohesion: 0.09
Nodes (25): _days(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), clean_name() (+17 more)

### Community 14 - "telecharger_sons.py"
Cohesion: 0.20
Nodes (13): audioset(), dcase_toycar(), done(), esc50(), fetch(), fsd50k(), one(), github_villes() (+5 more)

### Community 15 - "team.py"
Cohesion: 0.14
Nodes (14): ShopMember, _member(), _member_out(), MemberIn, MemberPatch, _perms(), team_activity(), team_add() (+6 more)

### Community 16 - "login"
Cohesion: 0.08
Nodes (12): cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_import_excel_500_lignes(), test_je_ne_sais_pas(), test_otp_mauvais_code_et_roles(), test_parcours_magasin_inscription_validation_catalogue() (+4 more)

### Community 17 - "territoire.ts"
Cohesion: 0.10
Nodes (28): ShopMap, Hit, Pin, PinMap(), here(), place(), LocationFields(), MapShop (+20 more)

### Community 18 - "re"
Cohesion: 0.06
Nodes (38): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), base(), build(), is_symptom_text() (+30 more)

### Community 19 - "auth.py"
Cohesion: 0.10
Nodes (33): OtpCode, change_password(), _issue(), login(), logout(), logout_all(), me(), me_patch() (+25 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.12
Nodes (39): Carnet 04_fusion_gguf, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), Cas de démonstration (demo_cases), DenseIndex.ensure_reference (vecteurs des fiches recalculés) (+31 more)

### Community 22 - "Session"
Cohesion: 0.13
Nodes (18): MechanicJob, _date(), _fill(), garage_of(), _job(), job_create(), job_delete(), job_get() (+10 more)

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
Cohesion: 0.16
Nodes (39): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+31 more)

### Community 29 - "numpy"
Cohesion: 0.07
Nodes (30): build_profile(), check_quality(), compare(), decode_wav(), features(), features_of(), frames_db(), _mel_filters() (+22 more)

### Community 30 - "verifier_causes.py"
Cohesion: 0.25
Nodes (10): afficher(), bilan(), enregistrer(), excerpt(), load_ver(), main(), principal_faults(), score() (+2 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.08
Nodes (25): DALIL en ligne (tunnel Cloudflare), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique, Fuite de numéros corrigée avant publication (+17 more)

### Community 32 - "professeur.py"
Cohesion: 0.13
Nodes (13): ExpertGPU, main_expert_gpu(), charger_lignes(), consignes(), installer_llama(), lancer_serveur(), lire_pieces(), main() (+5 more)

### Community 33 - "login"
Cohesion: 0.13
Nodes (15): login(), test_entretiens_a_faire_dans_la_liste_des_voitures(), test_diagnostic_rattache_a_la_voiture_et_historique(), test_profil_obligatoire_et_facultatif(), test_signalement_puis_liberation_du_matricule(), test_suppression_du_compte_efface_voitures_et_profil(), test_voitures_et_matricule_unique(), _variant() (+7 more)

### Community 34 - "darija.py"
Cohesion: 0.18
Nodes (13): _ar_word(), _clean_ar(), fix_typos(), _french_like_hits(), _norm_ar(), _replace_phrases(), to_french(), unknown_arabic() (+5 more)

### Community 35 - "i18n.ts"
Cohesion: 0.06
Nodes (40): Account(), remove(), AccountPage(), HistoryItem, Level, Panel, PasswordForm(), save() (+32 more)

### Community 36 - "test_retours.py"
Cohesion: 0.13
Nodes (20): test_diagnostic_et_session(), variant_id(), _client(), _contact(), _recommend(), test_adresse_ip_jamais_conservee(), test_retour_repete_par_le_meme_client_compte_une_fois(), test_retours_de_clients_differents_s_additionnent() (+12 more)

### Community 37 - "PartRequest"
Cohesion: 0.20
Nodes (14): PartRequest, RequestResponse, my_part_requests(), my_unseen(), request_out(), test_recapitulatif_de_la_semaine(), _cat(), _client() (+6 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (20): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+12 more)

### Community 39 - "construire_deck.js"
Cohesion: 0.12
Nodes (12): fs, icon(), md, path, pptxgen, RDS, React, ROOT (+4 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "test_deux_niveaux.py"
Cohesion: 0.17
Nodes (6): FamilyRerankedClassifier, FaultClassifier, _EncodeurFamilles, test_alpha_nul_rend_le_classifieur_de_base(), test_la_famille_fait_remonter_la_bonne_panne_et_somme_un(), test_modele_de_familles_encodeur()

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
Cohesion: 0.18
Nodes (4): main(), _cat(), _diag(), test_retours_deviennent_des_exemples()

### Community 46 - "UserVehicle"
Cohesion: 0.20
Nodes (14): UserVehicle, VehicleTransfer, transfer_accept(), transfer_preview(), TransferAcceptIn, vehicle_label(), accept(), _aware() (+6 more)

### Community 47 - "test_avis_mecanicien.py"
Cohesion: 0.22
Nodes (11): export(), principal_faults(), SecondOpinion, _diag(), _garage_verifie(), _other_wilaya_commune(), _register(), test_autre_piece_export_et_ouverture_a_tous() (+3 more)

### Community 48 - "test_professeur_eleve.py"
Cohesion: 0.08
Nodes (10): sign_weight(), avis(), test_causes_autre_rattrapees_par_nom_exact(), test_chaque_piece_a_une_panne_pour_le_melange(), test_fusion_quand_un_juge_n_avait_pas_la_piece_dans_sa_liste(), test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(), test_melange_des_classifieurs(), test_piece_nommee_pese_moins_dans_un_long_message() (+2 more)

### Community 49 - "app/page.tsx"
Cohesion: 0.11
Nodes (26): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+18 more)

### Community 50 - "sound.py"
Cohesion: 0.19
Nodes (15): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+7 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "test_notifications.py"
Cohesion: 0.17
Nodes (14): ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client(), test_envoi_reel_abonnement_perime_supprime(), test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client(), test_rappels_du_jour_une_seule_fois() (+6 more)

### Community 53 - "entrainer_sons.py"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 54 - "pathlib"
Cohesion: 0.05
Nodes (26): get_classifier(), fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages() (+18 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.23
Nodes (3): CLAUDE.md : consignes pour Claude Code, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), GRAPH_REPORT.md

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.10
Nodes (24): Application Android Capacitor, Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics) (+16 more)

### Community 58 - "Étape 7 sur Kaggle : traduction et entraînement"
Cohesion: 0.09
Nodes (13): eleve(), main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement (+5 more)

### Community 59 - "test_corrections_audit.py"
Cohesion: 0.09
Nodes (32): Shop, ShopBrand, ShopCategory, ShopClaim, _mark_observed(), part_request_create(), _set_links(), _copy_card() (+24 more)

### Community 60 - "occasion/page.tsx"
Cohesion: 0.06
Nodes (38): day(), JobPage(), patch(), remove(), MechanicPage(), NewJob(), save(), Check (+30 more)

### Community 61 - "models.py"
Cohesion: 0.03
Nodes (32): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+24 more)

### Community 62 - "preparer_space.py"
Cohesion: 0.22
Nodes (9): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+1 more)

### Community 63 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.11
Nodes (18): Registre des sources de données (data/SOURCES.md), CVFFAD Chine (CC BY 4.0, synthétique), RappelConso (Licence Ouverte Etalab), Exemples d'amorçage synthétiques du classifieur, Fiches de pannes DALIL (seed/faults.json), Forum L'Argus pannes (accord déclaré), Magasins de démonstration fictifs (is_demo), NHTSA plaintes et rappels (domaine public US) (+10 more)

### Community 64 - "Session"
Cohesion: 0.12
Nodes (21): brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers(), diagnosis_get(), dtc() (+13 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.24
Nodes (8): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Troisième série : photo, prix suivis, rappels, mécaniciens, carnet transmis, démo

### Community 66 - "sounds.py"
Cohesion: 0.18
Nodes (13): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), _avis(), _ecouter() (+5 more)

### Community 67 - "ShopRating"
Cohesion: 0.11
Nodes (19): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+11 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.10
Nodes (23): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+15 more)

### Community 69 - "seed.py"
Cohesion: 0.11
Nodes (11): Commune, Wilaya, geocode(), CommuneFinder, name_key(), place(), WilayaFilter, test_communes_d_oran_recodees_sans_changer_d_identifiant() (+3 more)

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.09
Nodes (13): device_id(), FailureLock, _https(), RateLimiter, set_session_cookie(), _Req, test_limite_par_appareil_et_plafond_par_adresse(), test_limite_sms_ne_depend_jamais_de_l_appareil() (+5 more)

### Community 71 - "admin.py"
Cohesion: 0.12
Nodes (16): AdminAction, VehicleRequest, admin_actions(), admin_claim(), admin_merge(), admin_plate_report_resolve(), admin_reject(), admin_reset_password() (+8 more)

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.16
Nodes (16): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+8 more)

### Community 73 - "test_professeur_eleve.py"
Cohesion: 0.12
Nodes (5): blend(), BlendedClassifier, part_proba(), test_melange_garde_l_ancien_modele_pour_la_darija(), test_melange_par_panne_et_selon_la_longueur()

### Community 74 - "Étape 8 : plan de la chaîne de diagnostic"
Cohesion: 0.25
Nodes (8): Étape 8 : plan de la chaîne de diagnostic, Cache des réponses de diagnostic, Indicateur de progression, Recherche hybride (Qwen3-Embedding + bge-reranker), Repli automatique si le modèle de langage ne répond pas, Variante D (chaîne complète + modèle affiné), Défaut : reclassement non chargé au démarrage (corrigé), Recherche hybride (vecteurs + reclassement int8)

### Community 75 - "DenseIndex"
Cohesion: 0.10
Nodes (6): DenseIndex, Hit, HybridIndex, KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases(), test_index_mots_cles_garde_sur_disque()

### Community 76 - "VehicleVariant"
Cohesion: 0.09
Nodes (40): Base, Brand, DtcCode, DtcPart, FaultPart, Model, PartReference, ProductFitment (+32 more)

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
Cohesion: 0.07
Nodes (35): main(), create_token(), totp_code(), totp_match(), clean_explanation(), push_host_ok(), cookie_client(), _enable_2fa() (+27 more)

### Community 81 - "Production : variables d'environnement"
Cohesion: 0.11
Nodes (19): environment, DALIL_ADMIN_PHONES, DALIL_ADMIN_REQUIRE_2FA, DALIL_CLASSIFIER_PATH, DALIL_CORS_ORIGINS, DALIL_DATA_DIR, DALIL_DATABASE_URL, DALIL_ENV (+11 more)

### Community 82 - "Configuration TypeScript"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 83 - "Vidéo commerciale DALIL : brief, scénarios et prompts"
Cohesion: 0.10
Nodes (19): 1. Brief, 2. Scénario principal : « Le bruit » (30 s), 3.1 Version 15 s verticale (Reels, TikTok), 3.2 Version « En panne sur la route » (20 s), 3.3 Version magasins (30 s, cible professionnelle), 3.4 Version mécaniciens (20 s), 3. Variantes, 4. Style visuel : dessin animé 3D, pas trop « cartoon » (+11 more)

### Community 84 - "sys"
Cohesion: 0.17
Nodes (10): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), convert(), _fuzzy(), main(), _slugs() (+2 more)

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

### Community 89 - "get_settings"
Cohesion: 0.05
Nodes (33): get_settings(), KnowledgeChunk, client_ip(), decode_token(), redis_client(), require_role(), dep(), _short_hmac() (+25 more)

### Community 90 - "test_serie3.py"
Cohesion: 0.05
Nodes (39): MediaBlob, client_hash(), family_of(), match(), recommend(), roadside(), specialty_names(), clean_jpeg() (+31 more)

### Community 91 - "Plan : référentiel des véhicules et nouveaux jeux de données"
Cohesion: 0.20
Nodes (15): Plan : référentiel des véhicules et nouveaux jeux de données, A priori P(famille | modèle, âge), DVSA MOT (Royaume-Uni, OGL v3), EU Safety Gate, Plaintes NHTSA (domaine public), Phase A : référentiel des véhicules (44 marques, 260 modèles), Phase B : collecte des nouvelles données, Phase C : apprentissage (a priori véhicule) (+7 more)

### Community 92 - "translation.py"
Cohesion: 0.06
Nodes (27): unknown_code(), _clock(), localize(), _long_phrases(), _lower(), _places(), _range(), table() (+19 more)

### Community 93 - "sys"
Cohesion: 0.19
Nodes (11): Commandes du projet, main(), is_val(), main(), reels(), write(), family_rows(), fault_to_part() (+3 more)

### Community 94 - "imports.py"
Cohesion: 0.07
Nodes (31): run(), PartCategory, admin_import(), admin_refs_import(), CatalogIndex, resolve_category(), resolve_variants(), search_categories() (+23 more)

### Community 95 - "safety.py"
Cohesion: 0.14
Nodes (14): _set_danger(), _any(), cleared_systems(), danger_kind(), danger_message(), _gap(), _plain(), text_is_dangerous() (+6 more)

### Community 96 - "csv"
Cohesion: 0.15
Nodes (19): fetch(), main(), aimechanic(), assign_split(), audioset(), cardiag(), clips_of(), dcase() (+11 more)

### Community 97 - "PartHold"
Cohesion: 0.13
Nodes (16): PartHold, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action(), shop_holds() (+8 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 100 - "demo_soutenance.py"
Cohesion: 0.13
Nodes (13): _clear_user(), main(), purge(), run(), _variant(), MaintenanceRecord, MaintenanceVisit, PriceWatch (+5 more)

### Community 101 - "assembler_melange.py"
Cohesion: 0.19
Nodes (9): test_health_dit_quand_les_modeles_sont_prets(), assembler(), main(), pannes_des_pieces(), pieces_principales(), afficher(), jeux(), main() (+1 more)

### Community 102 - "services/ratings.py"
Cohesion: 0.17
Nodes (7): client_key(), _aware(), clean_text(), _day(), had_contact(), summaries(), verified_stats()

### Community 103 - "shop_stats.py"
Cohesion: 0.12
Nodes (17): SearchEvent, ShopEvent, shop_detail(), shops_recommend(), category_lineage(), offers(), sells_condition(), _aware() (+9 more)

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "test_espace_magasin.py"
Cohesion: 0.24
Nodes (6): new_otp(), _owner(), test_catalogue_d_une_fiche_non_validee_cache_au_public(), test_code_fixe_des_tests_seulement_avec_les_sms_de_console(), test_les_exemples_du_modele_s_importent_sans_erreur(), test_mode_console_annonce_sans_donner_le_code()

### Community 106 - "main_tpu"
Cohesion: 0.22
Nodes (8): Expert, main_expert(), installer_vllm(), lancer_vllm(), main_tpu(), ProfesseurTPU, tpu_present(), main_questions()

### Community 107 - "schedule"
Cohesion: 0.17
Nodes (10): visit_out(), add_months(), _concerns(), due_count(), due_items(), items(), schedule(), _car() (+2 more)

### Community 108 - "kaggle_run.py"
Cohesion: 0.23
Nodes (16): cmd_adapter(), cmd_dataset(), cmd_dataset_camembert(), cmd_dataset_discussions(), cmd_dataset_eleve(), cmd_dataset_expert(), cmd_dataset_questions(), cmd_dataset_sons() (+8 more)

### Community 109 - "moteur.js"
Cohesion: 0.24
Nodes (8): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text(), toggle()

### Community 110 - "today_algiers"
Cohesion: 0.12
Nodes (14): today_algiers(), _check_past(), _clean(), _fill_paper(), _fill_visit(), maintenance_done(), maintenance_visit_update(), MaintenanceIn (+6 more)

### Community 113 - "pytest"
Cohesion: 0.06
Nodes (33): Geocoder, test_etat_ecrit_librement(), _account(), _add(), shop(), test_ajout_refuse_sans_compte_ou_en_double(), test_chaque_acces_coche_ou_non(), test_compte_supprime_quitte_l_equipe() (+25 more)

### Community 114 - "test_notes_avis.py"
Cohesion: 0.12
Nodes (31): freshness(), proximity(), rank(), rated(), recommend(), reliability(), score_shop(), ScoredShop (+23 more)

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.23
Nodes (11): chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go), ICOSNET (VPS Alger, Oran) (+3 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "collections"
Cohesion: 0.13
Nodes (11): test_choix_equilibre_entre_les_pieces(), test_etiquette_gardee_et_doublon_ecarte(), test_reecriture_gardee_ou_non(), test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), Ouedkniss : annonces anonymisées, agrégats seulement (+3 more)

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "DALIL : diagrammes de classes (UML)"
Cohesion: 0.25
Nodes (7): 0. Vue d'ensemble, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, DALIL : diagrammes de classes (UML), Régénérer les diagrammes

### Community 120 - "Rapport du pipeline de données (étape 6)"
Cohesion: 0.19
Nodes (13): Module de collecte collect(ctx) -> Iterator[Record], rejouable, Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses), Rapport du pipeline de données (étape 6), Fiche source : Chinese Vehicle Fleet Fault Association Dataset (`cvffad`), DVSA MOT Royaume-Uni (OGL v3), A priori par véhicule : taux d'échec par modèle, tranche de kilométrage et famille, Fiche source NHTSA plaintes (domaine public US) (+5 more)

### Community 121 - "run"
Cohesion: 0.18
Nodes (8): _bucket(), run(), alerts(), alert_count(), watch_out(), watches(), current(), test_saison_du_jour()

### Community 122 - "production_problems"
Cohesion: 0.19
Nodes (8): production_problems(), Settings, decrypt_secret(), encrypt_secret(), _fernet(), test_cle_de_la_double_authentification_separee(), test_reglages_de_production_exigent_la_securite(), test_reglages_de_production_refuses()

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
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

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

### Community 134 - "Plan : côté magasin"
Cohesion: 0.26
Nodes (12): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+4 more)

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

### Community 142 - "shop_team.py"
Cohesion: 0.23
Nodes (5): ShopActivity, log(), membership(), my_shops(), recipients()

### Community 143 - "fuel.py"
Cohesion: 0.16
Nodes (14): FuelFill, _fill_fuel(), fuel_add(), fuel_update(), FuelIn, _own_fill(), check_order(), fill_out() (+6 more)

### Community 144 - "exporter_sons_onnx.py"
Cohesion: 0.29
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
Cohesion: 0.22
Nodes (9): VehicleDocument, papers(), vehicle_booklet(), vehicle_out(), alerts(), current(), doc_out(), history() (+1 more)

### Community 149 - "test_pleins.py"
Cohesion: 0.24
Nodes (8): _car(), _d(), _f(), test_phrase_de_hausse_comprise_par_le_diagnostic(), test_plein_a_plein_avec_plein_partiel(), test_pleins_non_transmis_a_la_revente(), test_pleins_par_l_api(), test_pleins_prives()

### Community 150 - "test_occasion_saisons_carnet.py"
Cohesion: 0.22
Nodes (5): test_carnet_avec_et_sans_prix(), test_occasion_points_entretiens_et_rappels(), test_rappel_de_saison_une_fois_par_an_et_seulement_avec_une_voiture(), _variant(), _vide()

### Community 151 - "Product"
Cohesion: 0.07
Nodes (34): ContactEvent, Feedback, PricePoint, Product, _observe_feedback(), same_address(), _aware(), lowest() (+26 more)

### Community 153 - "Fiche source Forum L'Argus (accord déclaré, français)"
Cohesion: 0.24
Nodes (10): Fiche source Forum L'Argus (accord déclaré, français), Anonymisation des forums (auteurs, e-mails, liens, téléphones), Niveaux de confiance d'étiquette label_quality (solution, auteur, reponses, question), Forum Techniconnexion (accord déclaré, robots.txt ai-train=no), Réduction du bruit (citations blockquote, mentions du forum, clôtures de modérateurs), Jeux de test (data/test), Audit d'écriture d'Oran (darija, SMS) et son contrôle, 20 cas de démonstration (critère de l'étape 8) (+2 more)

### Community 155 - "run_diagnosis"
Cohesion: 0.09
Nodes (23): DiagnosisInput, _normalized(), _references(), run_diagnosis(), _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index(), test_arabe_incompris_message_clair(), test_diagnostic_en_darija() (+15 more)

### Community 158 - "models.py"
Cohesion: 0.04
Nodes (40): get_db(), make_engine(), Embedding, PushSubscription, RevokedToken, SecurityEvent, main(), send() (+32 more)

### Community 159 - "securite.spec.ts"
Cohesion: 0.33
Nodes (4): RFC-6238, inscrire(), phone(), uniq()

### Community 160 - "Skill « ajouter-source-donnees »"
Cohesion: 0.25
Nodes (6): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Modèle de données (tables shops, products, faults, knowledge_chunks…)

### Community 161 - "numpy"
Cohesion: 0.12
Nodes (15): ecart(), main(), meler(), normer(), notes(), rang(), choisir(), main() (+7 more)

### Community 162 - "me_delete"
Cohesion: 0.22
Nodes (4): NotificationSent, AccountDelete, me_delete(), clear_session_cookie()

### Community 163 - "load_classifier"
Cohesion: 0.25
Nodes (4): load_classifier(), OnnxEncoderClassifier, test_chargement_du_fichier(), test_chargement_avec_cible()

### Community 164 - "largus.py"
Cohesion: 0.05
Nodes (46): Record, collectors(), collect(), Context, SourceSpec, author_solution(), category_family(), clean_category() (+38 more)

### Community 165 - "test_papiers.py"
Cohesion: 0.42
Nodes (7): _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils(), test_magasins_contactes_et_passage_relie_au_magasin(), test_papier_expire_corrige_puis_supprime(), test_papiers_refus_et_voiture_d_un_autre()

### Community 166 - "Le marché automobile algérien (étude)"
Cohesion: 0.22
Nodes (10): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+2 more)

### Community 167 - "generer_word.py"
Cohesion: 0.36
Nodes (4): convertir(), en_ligne(), main(), taille_png()

### Community 168 - "PlateReport"
Cohesion: 0.25
Nodes (5): PlateReport, resolve_report(), admin_plate_reports(), format_plate(), test_matricule_normalise()

### Community 169 - "opinion_get"
Cohesion: 0.29
Nodes (3): opinion_cancel(), opinion_get(), opinions_list()

### Community 171 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (5): construire_schema(), ecrire_mpd_sql(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 177 - "AnswerIn"
Cohesion: 0.38
Nodes (3): AnswerIn, _clean(), OpinionIn

### Community 178 - "Plan de réalisation en 12 étapes"
Cohesion: 0.29
Nodes (6): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Redis facultatif pour limiteurs partagés, fakeredis en test, Plan de réalisation en 12 étapes, README de DALIL, Démarrage (DEMARRER-DALIL.bat, manuel, Docker), État par étape (section 11)

### Community 180 - "ConsoleSms"
Cohesion: 0.40
Nodes (3): ConsoleSms, get_sms_sender(), SmsSender

### Community 182 - "Installer DALIL sur un nouveau PC"
Cohesion: 0.33
Nodes (6): Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request

### Community 183 - "Application Android DALIL (Capacitor)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

### Community 187 - "Service worker"
Cohesion: 0.40
Nodes (3): CACHEABLE_API, PAGES, SHELL_URLS

## Knowledge Gaps
- **55 isolated node(s):** `RFC-6238`, `DEBIAN_FRONTEND`, `deploy/docker-compose.prod.yml avec Caddy (https)`, `Refus de démarrer avec des réglages de développement`, `Exemples d'amorçage synthétiques du classifieur` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1607 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `models.py` to `main.py`, `Plan : côté magasin`, `shop_team.py`, `fuel.py`, `vehicle_papers.py`, `Product`, `react`, `numpy`, `recalls.py`, `UserVehicle`, `pathlib`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `sounds.py`, `get_settings`, `test_serie3.py`, `PartHold`, `demo_soutenance.py`, `shop_stats.py`, `test_notes_avis.py`?**
  _High betweenness centrality (0.184) - this node is a cross-community bridge._
- **Are the 186 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 186 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-6238`, `DEBIAN_FRONTEND`, `deploy/docker-compose.prod.yml avec Caddy (https)` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `locale` be split into smaller, more focused modules?**
  _Cohesion score 0.10510510510510511 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `sys` to `Démonstration de soutenance (5 minutes)`, `demo_soutenance.py`, `Pipeline de données : traduction et chargement (2)`, `json`, `Loading`, `import_osm.py`, `export_retours.py`, `re`, `re`, `sys`, `Chaîne ML et carnets Kaggle (docs)`, `Installer DALIL sur un nouveau PC`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `Sécurité de DALIL (docs)`, `numpy`, `models.py`, `Suivi du projet (SUIVI.md)`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Should `account.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10552061495457722 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `locale`, `i18n.ts`, `Loading`, `t`, `app/page.tsx`, `territoire.ts`, `Écran du son moteur`, `api.ts`, `titled.ts`, `Maintenance.tsx`, `react`, `Loading`, `occasion/page.tsx`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._