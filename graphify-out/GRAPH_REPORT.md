# Graph Report - DALIL  (2026-12-05)

## Corpus Check
- 495 files · ~531,075 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 52 file(s) not represented in the graph (top: (none) 12, .ipynb 11, .jsonl 4)

## Summary
- 4107 nodes · 11750 edges · 164 communities (136 shown, 28 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1116 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b1d5403b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Tableau de bord voiture (entretien, pleins, prix)
- Compte client : voitures et signalements
- pipeline.py
- re
- Pipeline de données : traduction et chargement (2)
- Magasins : routeur et catalogue
- Classifieur à deux niveaux
- Pipeline : outils communs
- schemas.py
- export_retours.py
- Recherche dense (index de vecteurs)
- test_pipeline.py
- t
- ShopBrand
- Hébergement d'essai (Supabase, Space)
- seed.py
- Tests de l'API
- Inscription et espace magasin (site)
- Voyants et chaîne de diagnostic (2) (2)
- auth.py
- docker-compose local
- Chaîne ML et carnets Kaggle (docs)
- Vérification des causes
- Affiche QR et équipe (site)
- Équipe du magasin et pièces mises de côté (2)
- Shop
- Demandes, garages et dépannage (site) (2)
- Inscription et espace magasin (site) (2)
- Essais hybride et point zéro (résultats)
- decrypt_secret
- test_catalogue_rapide.py
- Suivi du projet (SUIVI.md)
- app/page.tsx
- Source Techniconnexion
- Véhicules et routes publiques
- test_inscription_magasin.py
- Source L'Argus
- Administration : signalements et journal
- diagrammes.mjs
- Jeu de test d'Oran
- Règle hors sujet et audits d'Oran (résultats)
- Équipe du magasin et pièces mises de côté
- Product
- Affiche QR et équipe (site) (2)
- Intégration continue (ci.yml)
- admin.py
- csv
- push_host_ok
- Plan référentiel et données
- api.ts
- numpy
- Forums et Techniconnexion (résultats)
- Abonnements push
- routers/ratings.py
- Voyants et chaîne de diagnostic
- Écran du son moteur
- Consignes du projet (CLAUDE.md)
- Sécurité de DALIL (docs)
- Génération des carnets Kaggle
- Recommandation des magasins (2)
- Base de données et notifications push
- models.py
- argparse
- Papers.tsx
- UserVehicle
- Démonstration de soutenance (5 minutes)
- CommuneFinder
- recommendation.py
- Application Android (Capacitor)
- field_validator
- Blocage après échecs (FailureLock)
- test_papiers.py
- Tests de la chaîne LLM
- Jeu d'entraînement commun
- imports.py
- oran_commune
- Vérification des causes (2)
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
- Photos (media) (2)
- Rappels constructeurs
- translation.py
- api
- evaluate.py
- darija.py
- production_problems
- run_diagnosis
- DALIL : cahier des charges allégé et bilan de réalisation
- specs-cas-utilisation.mjs
- main
- train_baseline.py
- securite.spec.ts
- test_espace_magasin.py
- Lecture d'archives en flux
- collections
- generer_mld_mpd.py
- Tests entretien (2)
- VehicleVariant
- moteur.js
- Plan côté magasin
- Parcours e2e
- Tests Android
- conftest.py
- build_vehicles.py
- Sauvegardes chiffrées
- Dependabot
- Bruits au diagnostic
- DALIL : diagrammes de cas d'utilisation (UML)
- Entraînement des sons
- owned_job
- FailureLock
- normalize_plate
- DALIL : modèle physique des données (MPD)
- RegisterIn
- Production : durcissement des conteneurs
- Son du moteur et vecteurs (2) (2)
- Icônes Android
- test_memoire_a_jour.py
- Production : service
- Icônes du site
- DALIL : modèle organisationnel des traitements (MOT, Merise)
- docker-compose de production
- Production : base
- Fiche téléphone (e2e)
- Activité Android
- Clés VAPID
- Embedder
- Production : site
- Production : web
- Dossier du mémoire
- Application FastAPI (main)
- Production : contrôles de santé
- Base de données et notifications push (2)
- Configuration et contrôles de production (3)
- En-têtes de sécurité du site
- Relecture L'Argus (résultats)
- Durcissement du serveur
- Service worker
- Vérification des sauvegardes
- Évaluation avec LLM

## God Nodes (most connected - your core abstractions)
1. `t()` - 215 edges
2. `User` - 205 edges
3. `api()` - 147 edges
4. `Shop` - 130 edges
5. `get_settings()` - 113 edges
6. `PartCategory` - 90 edges
7. `VehicleVariant` - 71 edges
8. `login()` - 70 edges
9. `UserVehicle` - 68 edges
10. `run_diagnosis()` - 62 edges

## Surprising Connections (you probably didn't know these)
- `1. Comptes, géographie, sécurité et notifications` --references--> `OtpCode`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `4. Pièces et connaissances de diagnostic` --references--> `KnowledgeChunk`  [INFERRED]
  docs/memoire/03-diagrammes-de-classes.md → backend/app/models.py
- `Boucles (cycles) du modèle` --references--> `owned_job()`  [INFERRED]
  docs/memoire/04-MCD-modele-conceptuel.md → backend/app/routers/mechanic.py
- `Diagnostic, demandes et retours` --references--> `variant_id()`  [INFERRED]
  docs/memoire/05-MLD-modele-logique.md → backend/tests/test_api.py
- `Magasins et catalogue` --references--> `variant_id()`  [INFERRED]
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

## Communities (164 total, 28 thin omitted)

### Community 0 - "Tableau de bord voiture (entretien, pleins, prix)"
Cohesion: 0.05
Nodes (76): CarDash(), CarForm(), report(), save(), Cars(), gauges(), HistoryItem, Level (+68 more)

### Community 1 - "Compte client : voitures et signalements"
Cohesion: 0.06
Nodes (61): User, alerts(), _check(), _clean(), _commit(), contacted_shops(), diagnoses(), _fill_fuel() (+53 more)

### Community 2 - "pipeline.py"
Cohesion: 0.10
Nodes (15): extract_dtc(), normalize(), non_fault_question(), _normalized(), _part_view(), _part_words(), _pick_questions(), question_bank() (+7 more)

### Community 3 - "re"
Cohesion: 0.12
Nodes (20): _norm_ar(), build(), clean_commune(), clean_wilaya(), fetch(), main(), norm(), brand_name() (+12 more)

### Community 4 - "Pipeline de données : traduction et chargement (2)"
Cohesion: 0.11
Nodes (21): client(), get_json(), read_jsonl(), sha1(), write_jsonl(), dump(), export_training(), load_source() (+13 more)

### Community 5 - "Magasins : routeur et catalogue"
Cohesion: 0.06
Nodes (56): ShopClaim, _can_see(), catalog_template(), _commit_shop(), contact_event(), feedback(), garage_specialties(), geocode() (+48 more)

### Community 6 - "Classifieur à deux niveaux"
Cohesion: 0.09
Nodes (16): build_pipeline(), FamilyRerankedClassifier, FaultClassifier, get_classifier(), load_classifier(), load_examples(), OnnxEncoderClassifier, train_baseline() (+8 more)

### Community 7 - "Pipeline : outils communs"
Cohesion: 0.11
Nodes (32): download(), Record, collectors(), collect(), Context, SourceSpec, aggregate(), _band() (+24 more)

### Community 8 - "schemas.py"
Cohesion: 0.12
Nodes (22): AnswersRequest, ContactEventIn, DiagnosisRequest, EngineSoundIn, FeedbackIn, _iso(), LoginIn, OtpRequest (+14 more)

### Community 9 - "export_retours.py"
Cohesion: 0.12
Nodes (11): export(), main(), principal_faults(), scrub(), Fault, parts_to_faults(), _cat(), _diag() (+3 more)

### Community 10 - "Recherche dense (index de vecteurs)"
Cohesion: 0.09
Nodes (9): get_embedder(), get_reranker(), _load(), DenseIndex, Hit, HybridIndex, KeywordIndex, test_cache_de_l_index_partage_entre_deux_bases() (+1 more)

### Community 11 - "test_pipeline.py"
Cohesion: 0.09
Nodes (21): chunk_rows(), LicenseError, fault_for(), primary_part_to_fault(), _rec(), test_chaque_source_a_sa_fiche_et_sa_licence(), test_chargement_refuse_sans_licence(), test_correspondance_anglais() (+13 more)

### Community 12 - "t"
Cohesion: 0.07
Nodes (55): Account(), remove(), AccountPage(), remove(), errText(), History(), PasswordForm(), save() (+47 more)

### Community 13 - "ShopBrand"
Cohesion: 0.16
Nodes (10): ProductFitment, ShopBrand, shops_recommend(), offers(), sells_condition(), _cat(), _shop(), test_les_plus_pres_d_abord_ou_le_moins_cher() (+2 more)

### Community 14 - "Hébergement d'essai (Supabase, Space)"
Cohesion: 0.07
Nodes (33): main(), Hébergement d'essai (Vercel, Hugging Face Space, Supabase), Sécurité Supabase (RLS, aucun droit pour anon/authenticated), assemble(), database_url(), main(), read_env(), secrets_file() (+25 more)

### Community 15 - "seed.py"
Cohesion: 0.10
Nodes (22): DtcCode, DtcPart, FaultPart, Model, PartReference, _load(), main(), purge_demo() (+14 more)

### Community 16 - "Tests de l'API"
Cohesion: 0.06
Nodes (34): _variant(), Brand, cat_id(), test_admin_saisie_terrain_apparait_sur_la_carte(), test_contact_et_retour_modifient_le_score(), test_demande_diffusee(), test_diagnostic_et_session(), test_health_dit_quand_les_modeles_sont_prets() (+26 more)

### Community 17 - "Inscription et espace magasin (site)"
Cohesion: 0.08
Nodes (37): FieldForm(), submit(), Claim, Inbox, Shop, cleanOpening(), DEFAULT_OPENING, HoursPicker() (+29 more)

### Community 18 - "Voyants et chaîne de diagnostic (2) (2)"
Cohesion: 0.08
Nodes (19): get_settings(), require_role(), dep(), Reranker, get_index(), test_jeu_d_affinage(), _diag(), FakeEmbedder (+11 more)

### Community 19 - "auth.py"
Cohesion: 0.06
Nodes (46): OtpCode, change_password(), _issue(), login(), logout(), logout_all(), me(), me_delete() (+38 more)

### Community 20 - "docker-compose local"
Cohesion: 0.05
Nodes (43): build, depends_on, environment, ports, volumes, NEXT_PUBLIC_API_URL, args, context (+35 more)

### Community 21 - "Chaîne ML et carnets Kaggle (docs)"
Cohesion: 0.12
Nodes (22): Carnet 04_fusion_gguf, Carnet 05_vecteurs, Audit d'écriture d'Oran (48 cas, réglage), bge-reranker-v2-m3 (reclassement), Contrôle d'écriture d'Oran (20 cas, jamais vu), Contrôle L'Argus (43 cas jamais vus), Contrôle Techniconnexion (39 cas jamais vus), DenseIndex.ensure_reference (vecteurs des fiches recalculés) (+14 more)

### Community 22 - "Vérification des causes"
Cohesion: 0.11
Nodes (19): folder(), build(), explanation(), french_examples(), export(), cause(), cause_changement(), cause_etat() (+11 more)

### Community 23 - "Affiche QR et équipe (site)"
Cohesion: 0.14
Nodes (18): ProfileForm(), save(), display, metadata, RootLayout(), viewport, TopBar(), Rec (+10 more)

### Community 24 - "Équipe du magasin et pièces mises de côté (2)"
Cohesion: 0.11
Nodes (15): ShopMember, _member(), _member_out(), MemberIn, MemberPatch, _perms(), team_activity(), team_add() (+7 more)

### Community 25 - "Shop"
Cohesion: 0.10
Nodes (16): Shop, admin_verification(), garage_of(), part_request_inbox(), _open_status(), _hh(), nearby_claimable(), _norm() (+8 more)

### Community 26 - "Demandes, garages et dépannage (site) (2)"
Cohesion: 0.07
Nodes (49): Garage, Garages(), GaragesPage(), Data, digits(), Help, HelpList(), contact() (+41 more)

### Community 27 - "Inscription et espace magasin (site) (2)"
Cohesion: 0.10
Nodes (28): ShopMap, Shops(), broadcast(), pickPhoto(), ShopsPage(), PartsPage(), COMMON, CONDITIONS (+20 more)

### Community 28 - "Essais hybride et point zéro (résultats)"
Cohesion: 0.18
Nodes (37): Variante A / D (chaîne complète), Jeu demo_cases (17 cas), Jeu dev_fr_synthetique (50 cas), Essai hybride int8 10x256, Modèle tfidf-lr-fault-20261114, Vecteurs quantifiés int8 (10x256), Essai hybride int8, vecteurs réparés, Essai mot seul, hybride (+29 more)

### Community 29 - "decrypt_secret"
Cohesion: 0.22
Nodes (6): decrypt_secret(), _fernet(), totp_code(), totp_match(), test_code_totp_conforme_a_la_norme(), test_double_authentification_de_bout_en_bout()

### Community 30 - "test_catalogue_rapide.py"
Cohesion: 0.25
Nodes (11): _csv(), jpeg(), _product(), _shop(), test_apercu_de_l_import_n_enregistre_rien(), test_import_de_500_lignes_sans_erreur(), test_photo_de_la_devanture(), test_photo_du_produit_envoyee_servie_remplacee_supprimee() (+3 more)

### Community 31 - "Suivi du projet (SUIVI.md)"
Cohesion: 0.07
Nodes (30): Recherche hybride (Qwen3-Embedding + bge-reranker), SUIVI.md : suivi du projet DALIL, Audit du texte (surcharge cognitive), Badge « Répond vite », Carnet d'entretien, Classifieur à deux niveaux (familles L'Argus, alpha 0,25), Compte client et voitures au matricule unique, Défaut : reclassement non chargé au démarrage (corrigé) (+22 more)

### Community 32 - "app/page.tsx"
Cohesion: 0.11
Nodes (24): Due, Home(), submit(), lastSummary(), upkeepWhen(), InstallApp(), installed(), InstallPrompt (+16 more)

### Community 33 - "Source Techniconnexion"
Cohesion: 0.09
Nodes (19): _plain(), author_solution(), collect(), domain(), is_diagnostic(), label(), mask_names(), own_text() (+11 more)

### Community 34 - "Véhicules et routes publiques"
Cohesion: 0.09
Nodes (24): Wilaya, brands(), categories(), communes(), _defer(), diagnosis(), diagnosis_answers(), diagnosis_get() (+16 more)

### Community 35 - "test_inscription_magasin.py"
Cohesion: 0.15
Nodes (10): Geocoder, _owner(), test_doublon_probable_signale_a_l_administrateur(), test_fermeture_exceptionnelle_et_reconfirmation(), test_fiche_de_l_equipe_proposee_puis_revendiquee_apres_appel(), test_horaires_invalides(), test_inscription_guidee_par_adresse(), test_recherche_adresse_dans_la_wilaya_d_oran() (+2 more)

### Community 36 - "Source L'Argus"
Cohesion: 0.11
Nodes (21): author_solution(), category_family(), clean_category(), collect(), _connect(), label(), mask_names(), post_number() (+13 more)

### Community 37 - "Administration : signalements et journal"
Cohesion: 0.15
Nodes (15): MechanicJob, _date(), _fill(), _job(), job_create(), job_delete(), job_get(), job_out() (+7 more)

### Community 38 - "diagrammes.mjs"
Cohesion: 0.08
Nodes (19): { chromium }, ICI, RACINE, rendu, require, SORTIE, tous, client (+11 more)

### Community 39 - "Jeu de test d'Oran"
Cohesion: 0.12
Nodes (15): test_conversion_des_fiches(), test_lignes_invalides_refusees_avec_la_raison(), test_modele_fourni_ne_contient_que_l_exemple(), test_vehicule_inconnu_garde_sans_vehicule_et_signale(), _as_list(), _first(), iter_records(), main() (+7 more)

### Community 40 - "Règle hors sujet et audits d'Oran (résultats)"
Cohesion: 0.23
Nodes (26): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Variante D (chaîne complète), Jeu demo_cases, Jeu dev_fr_synthetique, Classifieur familles L'Argus fort a0.25, Jeu largus_test (104 cas privés), Rapport Règle hors sujet (deux niveaux) (+18 more)

### Community 41 - "Équipe du magasin et pièces mises de côté"
Cohesion: 0.14
Nodes (15): PartHold, hold_cancel(), hold_create(), HoldAction, HoldIn, holds_mine(), shop_hold_action(), shop_holds() (+7 more)

### Community 42 - "Product"
Cohesion: 0.13
Nodes (19): PricePoint, Product, _aware(), _month_ends(), _point(), _points(), _record_prices(), _state() (+11 more)

### Community 43 - "Affiche QR et équipe (site) (2)"
Cohesion: 0.08
Nodes (33): Cause, DiagnosticResult(), answer(), Family, Part, PartLabel(), Question, Ref (+25 more)

### Community 44 - "Intégration continue (ci.yml)"
Cohesion: 0.10
Nodes (28): runs-on, steps, DALIL_DATABASE_URL, GITHUB_TOKEN, runs-on, steps, runs-on, steps (+20 more)

### Community 45 - "admin.py"
Cohesion: 0.06
Nodes (42): Base, _clear_user(), main(), purge(), run(), AdminAction, ContactEvent, DiagnosisSession (+34 more)

### Community 46 - "csv"
Cohesion: 0.15
Nodes (19): fetch(), main(), aimechanic(), assign_split(), audioset(), cardiag(), clips_of(), dcase() (+11 more)

### Community 47 - "push_host_ok"
Cohesion: 0.33
Nodes (3): push_host_ok(), test_abonnement_aux_notifications_vers_une_adresse_quelconque_refuse(), test_services_de_notification_reels_acceptes()

### Community 48 - "Plan référentiel et données"
Cohesion: 0.11
Nodes (25): Le marché automobile algérien (étude), Contrefaçon et pénurie de pièces, Écarts avec le référentiel (Chevrolet, Citroën, Mazda, Mitsubishi absents), Montée des marques chinoises, 70 % de diesel dans les reventes, Oran, 3e wilaya du parc, 48 % des voitures ont 20 ans ou plus, Parc automobile ONS au 31/12/2020 (+17 more)

### Community 49 - "api.ts"
Cohesion: 0.07
Nodes (53): Requêtes sortantes : SSRF, redirection ouverte, désérialisation, Login(), go(), submit(), LoginPage(), PasswordInput(), Saved, Answer (+45 more)

### Community 50 - "numpy"
Cohesion: 0.05
Nodes (49): utcnow(), VehicleSoundCheck, VehicleSoundProfile, _analyse(), _car(), diagnosis_sound(), _profile(), sound_check() (+41 more)

### Community 51 - "Forums et Techniconnexion (résultats)"
Cohesion: 0.26
Nodes (24): Jeu audit_ecriture_oran, Jeu audit_ecriture_oran_controle, Jeu demo_cases, Jeu dev_fr_synthetique, Reranker de familles L'Argus (fort, a0.25), Reranker de familles L'Argus + Techniconnexion (fort), Résultats forums-techniconnexion (20261127-0022), Jeu largus_controle (43 cas) (+16 more)

### Community 52 - "Abonnements push"
Cohesion: 0.17
Nodes (14): ConsolePush, _sub(), test_abonnement_essai_et_desabonnement(), test_compte_supprime_plus_de_notifications(), test_demande_de_piece_prevenue_aux_magasins_puis_au_client(), test_envoi_reel_abonnement_perime_supprime(), test_mise_de_cote_prevenue_des_deux_cotes_dans_la_langue_du_client(), test_rappels_du_jour_une_seule_fois() (+6 more)

### Community 53 - "routers/ratings.py"
Cohesion: 0.09
Nodes (26): ShopRating, admin_rating_hide(), admin_rating_show(), admin_ratings(), _rating(), rating_delete(), rating_put(), rating_reply() (+18 more)

### Community 54 - "Voyants et chaîne de diagnostic"
Cohesion: 0.15
Nodes (10): fault_scores(), light_table(), LitLight, parse(), phrases(), _pick(), stop_messages(), _main() (+2 more)

### Community 55 - "Écran du son moteur"
Cohesion: 0.13
Nodes (22): Check, EngineSound(), record(), reset(), Hint, Like, Listen, Result (+14 more)

### Community 56 - "Consignes du projet (CLAUDE.md)"
Cohesion: 0.14
Nodes (9): CLAUDE.md : consignes pour Claude Code, Pile technique (FastAPI, SQLAlchemy, Alembic, Next.js, PostgreSQL+PostGIS+pgvector), Installer DALIL sur un nouveau PC, Claude Code lit CLAUDE.md et SUIVI.md, Éléments hors GitHub (modèles, données privées, secrets), Lanceur DEMARRER-DALIL.bat, Prérequis (Git, Python 3.12, Node.js 22), Une branche par tâche et pull request (+1 more)

### Community 57 - "Sécurité de DALIL (docs)"
Cohesion: 0.13
Nodes (19): Sécurité de DALIL (docs/securite.md), Authentification (scrypt, mots de passe faibles refusés), Blocage par numéro (10 échecs en 15 min), Chaîne d'approvisionnement (pip-audit, npm audit, Dependabot, images sans root), Domaine derrière Cloudflare contre les DDoS, Codes de secours de la double authentification, Contrôle d'accès côté serveur (404 identique, jeton des diagnostics), Jeton en cookie HttpOnly + protection CSRF (X-DALIL-CSRF) (+11 more)

### Community 58 - "Génération des carnets Kaggle"
Cohesion: 0.13
Nodes (13): main(), notebook(), Carnet 01_traduction, Carnets 02_encodeur (fr, en+fr), Carnet 03_lora_llm, Carnets 02_camembert_familles et 02_camembert_pieces, Étape 7 sur Kaggle : traduction et entraînement, GPU T4 gratuit de Kaggle (+5 more)

### Community 59 - "Recommandation des magasins (2)"
Cohesion: 0.11
Nodes (25): PartCategory, SearchEvent, ShopCategory, ShopEvent, garages_recommend(), part_request_create(), family_of(), match() (+17 more)

### Community 60 - "Base de données et notifications push"
Cohesion: 0.08
Nodes (18): NotificationSent, PushSubscription, send(), EndpointIn, Keys, push_config(), push_subscribe(), push_test() (+10 more)

### Community 61 - "models.py"
Cohesion: 0.02
Nodes (53): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+45 more)

### Community 62 - "argparse"
Cohesion: 0.15
Nodes (15): Application Android Capacitor, Commandes du projet, Application mobile et PWA (APK sans secret, version commerciale https), Application Android (Capacitor) et PWA, main(), main(), is_val(), main() (+7 more)

### Community 63 - "Papers.tsx"
Cohesion: 0.14
Nodes (21): addMonths(), da(), Data, day(), Draft, Kind, KINDS, PaperForm() (+13 more)

### Community 64 - "UserVehicle"
Cohesion: 0.06
Nodes (37): FuelFill, MaintenanceVisit, UserVehicle, VehicleDocument, VehicleTransfer, papers(), vehicle_label(), _by_kind() (+29 more)

### Community 65 - "Démonstration de soutenance (5 minutes)"
Cohesion: 0.24
Nodes (8): Démonstration de soutenance (5 minutes), Script app.demo_soutenance (compte fictif rejouable), Dernier diagnostic relisible hors ligne, Déroulé de la démonstration en 5 minutes, Honnêteté des chiffres (64-67 % top-3 sur vrais textes), Purge des données de démonstration (seed --purge-demo), À faire avant d'ouvrir au public, Troisième série : photo, prix suivis, rappels, mécaniciens, carnet transmis, démo

### Community 66 - "CommuneFinder"
Cohesion: 0.19
Nodes (4): CommuneFinder, communes_of(), name_key(), WilayaFilter

### Community 67 - "recommendation.py"
Cohesion: 0.12
Nodes (31): freshness(), proximity(), rank(), rated(), recommend(), reliability(), score_shop(), ScoredShop (+23 more)

### Community 68 - "Application Android (Capacitor)"
Cohesion: 0.11
Nodes (21): config, url, dependencies, @capacitor/android@^9.0.0, @capacitor/app@^9.0.2, @capacitor/core@^9.0.0, description, devDependencies (+13 more)

### Community 69 - "field_validator"
Cohesion: 0.13
Nodes (7): _clean_name(), MePatch, ShopIn, ShopPatch, VehicleIn, check_specialties(), check_opening()

### Community 70 - "Blocage après échecs (FailureLock)"
Cohesion: 0.17
Nodes (5): RateLimiter, redis_client(), test_limiteur_ne_grossit_pas_sans_fin(), test_trop_de_sms_pour_un_meme_numero(), test_limite_d_essais_par_vrai_client_derriere_le_relais()

### Community 71 - "test_papiers.py"
Cohesion: 0.42
Nodes (7): _car(), _d(), test_controle_et_assurance_rappels_et_renouvellement(), test_etats_et_seuils(), test_magasins_contactes_et_passage_relie_au_magasin(), test_papier_expire_corrige_puis_supprime(), test_papiers_refus_et_voiture_d_un_autre()

### Community 72 - "Tests de la chaîne LLM"
Cohesion: 0.17
Nodes (15): Fake, fake(), install(), _run(), test_cache_expire(), test_cache_une_question_identique_ne_coute_qu_un_appel(), test_cas_de_demonstration_en_mode_complet_avec_modele(), test_le_classifieur_seul_n_appelle_pas_le_modele() (+7 more)

### Community 73 - "Jeu d'entraînement commun"
Cohesion: 0.16
Nodes (12): test_poids_seuil_doublons_et_fuite(), test_regle_largus_famille_et_poids_mesures(), test_regle_techniconnexion_double_accord(), test_validation_stable(), _write(), build(), is_symptom_text(), is_val() (+4 more)

### Community 74 - "imports.py"
Cohesion: 0.08
Nodes (29): km(), main(), nearest_commune(), prepare(), read_osm(), run(), write_visit_list(), Commune (+21 more)

### Community 75 - "oran_commune"
Cohesion: 0.10
Nodes (21): oran_commune(), _clio(), _register(), test_demande_de_piece_au_nom_du_garage(), test_suppression_du_compte_efface_les_voitures_des_clients(), test_type_de_compte_a_l_inscription(), test_voitures_des_clients_et_historique(), test_cookie_de_session_httponly_et_protege_contre_le_csrf() (+13 more)

### Community 76 - "Vérification des causes (2)"
Cohesion: 0.16
Nodes (12): _rows(), test_intervalle_wilson(), test_separateur_unicode_dans_un_texte(), test_tirage_stratifie_et_mesure(), labelled(), main(), measure(), part_names() (+4 more)

### Community 77 - "Dépendances du site"
Cohesion: 0.08
Nodes (30): dependencies, leaflet@^1.9.4, next@^15.5.29, qrcode-generator@2.0.4, react@^19.3.1, react-dom@^19.3.1, devDependencies, @playwright/test@^1.65.1 (+22 more)

### Community 78 - "outils.mjs"
Cohesion: 0.17
Nodes (16): classe(), FK_LABEL, ICI, liens(), OPS, SCHEMA, T, table() (+8 more)

### Community 79 - "Cahier des charges"
Cohesion: 0.08
Nodes (25): Dépendances du backend (FastAPI, SQLAlchemy, Alembic, scikit-learn, pywebpush, redis…), Dépendances ML (torch CPU, transformers) pour recherche hybride, Redis facultatif pour limiteurs partagés, fakeredis en test, OpenStreetMap magasins (ODbL), Cahier des charges DALIL, Acteurs et parcours (automobiliste, mécanicien, magasin, administrateur), API REST /api/v1, Architecture : une API, trois moteurs, une base PostgreSQL/PostGIS/pgvector (+17 more)

### Community 80 - "test_securite.py"
Cohesion: 0.11
Nodes (21): main(), _enable_2fa(), _h(), _register(), test_ancien_jeton_echange_contre_le_cookie(), test_codes_de_secours_a_usage_unique(), test_commande_serveur_pour_les_administrateurs(), test_compte_supprime_jeton_inutilisable() (+13 more)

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
Nodes (10): uniq, changed, newest(), SOURCES, stamp, ANDROID, env, out (+2 more)

### Community 86 - "Registre des sources de données (data/SOURCES.md)"
Cohesion: 0.06
Nodes (42): Skill « ajouter-source-donnees », Déclarer la source (SourceSpec, fiche, ligne SOURCES.md), Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances, Module de collecte collect(ctx) -> Iterator[Record], rejouable, Relier à la taxonomie (reconcile, fault_for, label_quality), Tester, charger, mesurer (non-régression sur les 20 cas de démo), Dépendances du pipeline de données (pandas, numpy, py7zr, inflate64), Dépendances de traduction (torch, transformers, sentencepiece, sacremoses) (+34 more)

### Community 87 - "Essais à Oran (protocole)"
Cohesion: 0.13
Nodes (17): Étape 11 : essais à Oran (protocole et compte rendu), Consentement et codes anonymes (loi 18-07), Convertisseur oran_csv_to_jsonl, Essai des automobilistes, Essai chronométré des magasins, Jeu de test constitué par les mécaniciens (200 cas), Mesures des essais (top-1/top-3, temps, utilité), Modèle de compte rendu des essais (+9 more)

### Community 88 - "@playwright/test"
Cohesion: 0.07
Nodes (21): rows, uniq, DB, inscrire(), uniq, inscrire(), phone(), uniq() (+13 more)

### Community 89 - "llm.py"
Cohesion: 0.09
Nodes (17): AnthropicProvider, build_user_message(), _CallBudget, clean_explanation(), get_llm(), LLMProvider, OpenAICompatProvider, _parse_json() (+9 more)

### Community 90 - "Photos (media) (2)"
Cohesion: 0.11
Nodes (7): clean_jpeg(), DbStorage, Storage, test_photo_refusee(), test_erreur_imprevue_sans_details_techniques(), Fichiers envoyés (JPEG nettoyés, bombe zip, XXE), Espace magasin (phases 1 à 4, idées A à E)

### Community 91 - "Rappels constructeurs"
Cohesion: 0.15
Nodes (18): KnowledgeChunk, brand_key(), car_identity(), for_car(), _generation_after(), index(), _index(), norm() (+10 more)

### Community 92 - "translation.py"
Cohesion: 0.06
Nodes (24): arabic_content(), security_layer(), unexpected_error(), client_ip(), _trusted_proxy(), _days(), localize(), _long_phrases() (+16 more)

### Community 93 - "api"
Cohesion: 0.08
Nodes (38): Admin(), act(), resetPassword(), resolvePlate(), upload(), Metrics, pct(), PlateReport (+30 more)

### Community 94 - "evaluate.py"
Cohesion: 0.38
Nodes (17): Cas de démonstration (demo_cases), Jeu dev synthétique (dev_fr_synthetique), Variante A : TF-IDF + régression logistique, Variante C : recherche + modèle de langage, Variante D : chaîne complète, Premier banc, Hors sujet jugé sur le domaine, Seuil 0,12 (+9 more)

### Community 95 - "darija.py"
Cohesion: 0.18
Nodes (13): _ar_word(), _french_like_hits(), _replace_phrases(), to_french(), strip_accents(), test_diagnostic_en_darija(), test_francais_inchange(), test_hors_sujet_en_darija_refuse() (+5 more)

### Community 96 - "production_problems"
Cohesion: 0.38
Nodes (5): production_problems(), Settings, test_cle_de_la_double_authentification_separee(), test_reglages_de_production_exigent_la_securite(), test_reglages_de_production_refuses()

### Community 97 - "run_diagnosis"
Cohesion: 0.12
Nodes (16): warmup(), preimport(), DiagnosisInput, informative_words(), _references(), run_diagnosis(), _diagnose(), test_diagnostics_simultanes_pendant_la_reconstruction_des_index() (+8 more)

### Community 98 - "DALIL : cahier des charges allégé et bilan de réalisation"
Cohesion: 0.11
Nodes (17): 10. Chiffres clés, 1. Le projet, 2. Problème et solution, 3. Acteurs, 4.1 Diagnostic, 4.2 Pièces et magasins, 4.3 Compte client, 4.4 Espace magasin (+9 more)

### Community 99 - "specs-cas-utilisation.mjs"
Cohesion: 0.12
Nodes (7): admin, automobiliste, client, diagrammes, global, magasin, mecanicien

### Community 100 - "main"
Cohesion: 0.40
Nodes (5): test_banc_evaluation(), load_cases(), main(), ranked_parts(), run()

### Community 101 - "train_baseline.py"
Cohesion: 0.21
Nodes (7): fiche_examples(), corpus_examples(), evaluate(), fault_to_part(), main(), relabel(), train_on_set()

### Community 102 - "securite.spec.ts"
Cohesion: 0.33
Nodes (4): RFC-6238, inscrire(), phone(), uniq()

### Community 103 - "test_espace_magasin.py"
Cohesion: 0.21
Nodes (6): new_otp(), _owner(), test_catalogue_d_une_fiche_non_validee_cache_au_public(), test_code_fixe_des_tests_seulement_avec_les_sms_de_console(), test_les_exemples_du_modele_s_importent_sans_erreur(), test_mode_console_annonce_sans_donner_le_code()

### Community 104 - "Lecture d'archives en flux"
Cohesion: 0.20
Nodes (3): ZipMemberStream, test_lecture_en_flux_d_un_zip(), test_reprise_apres_coupure_reseau()

### Community 105 - "collections"
Cohesion: 0.26
Nodes (5): test_numero_dans_le_modele_masque_date_et_nombres_intacts(), anonymize(), main(), scrub(), Ouedkniss : annonces anonymisées, agrégats seulement

### Community 106 - "generer_mld_mpd.py"
Cohesion: 0.24
Nodes (5): construire_schema(), ecrire_mpd_sql(), exporter_schema(), tables_ordonnees(), type_sql()

### Community 107 - "Tests entretien (2)"
Cohesion: 0.36
Nodes (11): _car(), _history(), _plan(), test_annuler_la_derniere_operation_retire_le_passage(), test_carburant_et_sans_historique(), test_carnet_corriger_puis_supprimer_un_passage(), test_carnet_refus_et_carnet_d_un_autre(), test_carnet_un_passage_plusieurs_operations_prix_et_garage() (+3 more)

### Community 108 - "VehicleVariant"
Cohesion: 0.08
Nodes (34): VehicleVariant, rise(), login(), test_entretiens_a_faire_dans_la_liste_des_voitures(), test_diagnostic_rattache_a_la_voiture_et_historique(), test_profil_obligatoire_et_facultatif(), test_signalement_puis_liberation_du_matricule(), test_suppression_du_compte_efface_voitures_et_profil() (+26 more)

### Community 109 - "moteur.js"
Cohesion: 0.27
Nodes (7): draw(), exit(), exitEll(), exitRect(), measure(), parse(), text()

### Community 110 - "Plan côté magasin"
Cohesion: 0.26
Nodes (12): Plan : côté magasin, Idée A : affiche avec code QR, Idée B : « Ouvert maintenant », Idée C : photo de la devanture, Idée D : badge « Répond vite », Idée E : rappel de mise à jour des prix, Phase 1 : inscription guidée, adresse et vérification, Phase 2 : catalogue plus rapide (+4 more)

### Community 113 - "conftest.py"
Cohesion: 0.13
Nodes (16): admin_headers(), client(), db(), _db(), _h(), _register(), test_changer_son_mot_de_passe_et_reinitialisation_par_l_administrateur(), test_compte_supprime_libere_le_numero() (+8 more)

### Community 114 - "build_vehicles.py"
Cohesion: 0.29
Nodes (5): clean_name(), _dump(), main(), norm(), variants_for()

### Community 115 - "Sauvegardes chiffrées"
Cohesion: 0.19
Nodes (12): DALIL en ligne (tunnel Cloudflare), chiffrer(), sauvegarde.sh script, Mise en ligne (étape 12) : plan et décisions, Adresse réelle des clients derrière le frontal, Déclaration préalable à l'ANPDP, deploy/docker-compose.prod.yml avec Caddy (https), Hébergement en Algérie (4 cœurs, 12 Go) (+4 more)

### Community 116 - "Dependabot"
Cohesion: 0.17
Nodes (11): next-et-react, patterns, day, interval, updates, directory, groups, open-pull-requests-limit (+3 more)

### Community 117 - "Bruits au diagnostic"
Cohesion: 0.20
Nodes (7): fault_scores(), for_diagnosis(), HeardSound, parse(), phrases(), sound_table(), test_table_des_bruits_et_pannes()

### Community 118 - "DALIL : diagrammes de cas d'utilisation (UML)"
Cohesion: 0.20
Nodes (9): 1. Vue globale, 2. Automobiliste : diagnostic et recherche de pièce, 3. Client inscrit : voitures et services du compte, 4. Espace magasin : gérant et employés, 5. Mécanicien, 6. Administrateur, Acteurs, DALIL : diagrammes de cas d'utilisation (UML) (+1 more)

### Community 119 - "Entraînement des sons"
Cohesion: 0.25
Nodes (5): entrainer(), _fit(), manifest(), read(), vecteurs()

### Community 120 - "owned_job"
Cohesion: 0.22
Nodes (7): owned_job(), 1. Cœur : diagnostic, pièces, véhicules, magasins, 2. Compte client : voitures, carnet, papiers, pleins, sons, revente, dossiers des mécaniciens, 3. Magasin : gérance, équipe, revendication, avis, catalogue, pièces mises de côté, Boucles (cycles) du modèle, DALIL : modèle conceptuel des données (MCD, Merise), Règles de gestion principales

### Community 121 - "FailureLock"
Cohesion: 0.31
Nodes (3): FailureLock, test_blocage_par_numero_apres_trop_d_echecs(), test_limiteurs_partages_dans_redis()

### Community 123 - "DALIL : modèle physique des données (MPD)"
Cohesion: 0.25
Nodes (7): 1. Comptes, géographie, sécurité et notifications, 2. Référentiel des véhicules et voitures du client, 3. Magasins, équipe, catalogue et avis, 4. Pièces et connaissances de diagnostic, 5. Diagnostic, demandes de pièces, contacts et retours, Choix physiques, DALIL : modèle physique des données (MPD)

### Community 125 - "Production : durcissement des conteneurs"
Cohesion: 0.20
Nodes (10): cap_drop, depends_on, read_only, restart, security_opt, tmpfs, volumes, condition (+2 more)

### Community 126 - "Son du moteur et vecteurs (2) (2)"
Cohesion: 0.27
Nodes (5): build(), __init__(), lin(), main(), read()

### Community 127 - "Icônes Android"
Cohesion: 0.22
Nodes (6): DENSITIES, png(), require, RES, sharp, symbol

### Community 129 - "Production : service"
Cohesion: 0.22
Nodes (9): build, environment, restart, security_opt, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+1 more)

### Community 130 - "Icônes du site"
Cohesion: 0.22
Nodes (4): favicons, out, PUB, symbolInner

### Community 131 - "DALIL : modèle organisationnel des traitements (MOT, Merise)"
Cohesion: 0.33
Nodes (5): 1. Diagnostic et recherche de pièce, 2. Inscription et validation d'un magasin, 3. Demande de pièce diffusée aux magasins, 4. Pièce mise de côté, DALIL : modèle organisationnel des traitements (MOT, Merise)

### Community 132 - "docker-compose de production"
Cohesion: 0.25
Nodes (7): services, volumes, cache, caddy_config, caddy_data, pgdata, uploads

### Community 133 - "Production : base"
Cohesion: 0.25
Nodes (8): depends_on, environment, image, ports, restart, volumes, DALIL_DOMAIN, caddy

### Community 134 - "Fiche téléphone (e2e)"
Cohesion: 0.25
Nodes (3): constats, mesures, report

### Community 138 - "Production : site"
Cohesion: 0.33
Nodes (7): build, DALIL_API_INTERNAL, NEXT_PUBLIC_API_URL, WITH_ML, args, context, build

### Community 139 - "Production : web"
Cohesion: 0.29
Nodes (7): web, cap_drop, depends_on, read_only, restart, security_opt, tmpfs

### Community 140 - "Dossier du mémoire"
Cohesion: 0.50
Nodes (3): Dossier du mémoire, Les diagrammes, Régénérer (après une migration ou un changement)

### Community 141 - "Application FastAPI (main)"
Cohesion: 0.38
Nodes (6): En-têtes et CSP avec nonce par page, API_ORIGIN, config, csp(), middleware(), proxy()

### Community 146 - "Production : contrôles de santé"
Cohesion: 0.47
Nodes (6): healthcheck, healthcheck, interval, retries, start_period, test

### Community 151 - "Base de données et notifications push (2)"
Cohesion: 0.60
Nodes (5): Application Android DALIL (Capacitor), Deux versions : essai (adresse demandée) et commerciale (adresse fixe), Reste à faire avant le Play Store (signature, .aab, FCM, iPhone), Écran local « DALIL ne répond pas » (Réessayer, Changer l'adresse), Écran local « Adresse de DALIL » (version d'essai)

## Knowledge Gaps
- **55 isolated node(s):** `DEBIAN_FRONTEND`, `RFC-6238`, `deploy/docker-compose.prod.yml avec Caddy (https)`, `Refus de démarrer avec des réglages de développement`, `Champ kind : complaint/qa pour l'entraînement, recall/stat pour la base de connaissances` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1329 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Carte du code` connect `models.py` to `UserVehicle`, `pipeline.py`, `recommendation.py`, `Demandes, garages et dépannage (site) (2)`, `Équipe du magasin et pièces mises de côté`, `Rappels constructeurs`, `Plan côté magasin`, `numpy`, `Bruits au diagnostic`, `Écran du son moteur`, `Consignes du projet (CLAUDE.md)`, `llm.py`, `Photos (media) (2)`, `Recommandation des magasins (2)`, `Base de données et notifications push`, `Shop`?**
  _High betweenness centrality (0.178) - this node is a cross-community bridge._
- **Are the 175 inferred relationships involving `User` (e.g. with `main()` and `_clear_user()`) actually correct?**
  _`User` has 175 INFERRED edges - model-reasoned connections that need verification._
- **What connects `DEBIAN_FRONTEND`, `RFC-6238`, `deploy/docker-compose.prod.yml avec Caddy (https)` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Tableau de bord voiture (entretien, pleins, prix)` be split into smaller, more focused modules?**
  _Cohesion score 0.0496620628856891 - nodes in this community are weakly interconnected._
- **Why does `Commandes du projet` connect `argparse` to `Démonstration de soutenance (5 minutes)`, `Pipeline de données : traduction et chargement (2)`, `train_baseline.py`, `Jeu de test d'Oran`, `export_retours.py`, `imports.py`, `Affiche QR et équipe (site) (2)`, `Jeu d'entraînement commun`, `admin.py`, `Vérification des causes (2)`, `Sauvegardes chiffrées`, `evaluate.py`, `Vérification des causes`, `Essais à Oran (protocole)`, `Consignes du projet (CLAUDE.md)`, `Sécurité de DALIL (docs)`, `models.py`, `Son du moteur et vecteurs (2) (2)`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Should `Compte client : voitures et signalements` be split into smaller, more focused modules?**
  _Cohesion score 0.06315789473684211 - nodes in this community are weakly interconnected._
- **Why does `User` connect `Compte client : voitures et signalements` to `Magasins : routeur et catalogue`, `seed.py`, `Voyants et chaîne de diagnostic (2) (2)`, `auth.py`, `Équipe du magasin et pièces mises de côté (2)`, `Shop`, `decrypt_secret`, `Véhicules et routes publiques`, `Administration : signalements et journal`, `Équipe du magasin et pièces mises de côté`, `Product`, `admin.py`, `numpy`, `routers/ratings.py`, `Recommandation des magasins (2)`, `Base de données et notifications push`, `models.py`, `UserVehicle`, `imports.py`, `test_securite.py`, `VehicleVariant`, `conftest.py`, `owned_job`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._