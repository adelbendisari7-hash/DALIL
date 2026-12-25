# DALIL — consignes pour Claude Code

Cahier des charges complet : `docs/cahier-des-charges.md` (le relire pour toute étape ; la section 11 donne le plan en 12 étapes).

**Suivi : `docs/SUIVI.md`.**
- **Au début de chaque session**, le lire en premier : il dit ce qui est fait, les décisions en attente et les prochaines actions. Reprendre à partir de là, sans redemander à l'utilisateur où on en est.
- **À la fin de chaque étape, et après chaque décision**, le mettre à jour : état des étapes, résultats, prochaines actions, journal.

## Conventions
- Backend en Python avec FastAPI, SQLAlchemy et Alembic (`backend/`) ; frontend en Next.js avec TypeScript (`frontend/`) ; base PostgreSQL + PostGIS + pgvector (SQLite accepté en local et dans les tests).
- Aucune donnée externe sans licence notée dans `data/SOURCES.md`.
- Tout texte d'interface passe par les fichiers de traduction (`frontend/messages/fr.json`, `ar.json`) via `t()`.
- Le modèle de langage est appelé derrière une interface unique (`backend/app/services/diagnosis/llm.py`), pour pouvoir changer de fournisseur.
- Chaque point d'entrée a un test ; chaque script de données est rejouable.
- Ne jamais inventer de magasin, de prix ou de référence de pièce : données de démonstration clairement marquées comme fictives (`is_demo`, préfixe « [DÉMO] », références « FICTIF-… »). Une référence de pièce est toujours lue dans une table, jamais générée par un modèle.
- Avant de chercher dans le code, lire `graphify-out/GRAPH_REPORT.md` et interroger le graphe ; ne relire un fichier que pour le modifier.
- Mettre à jour le graphe (`/graphify`, mode incrémental) à la fin de chaque étape, avant le commit.
- Au début de chaque étape, lister les skills disponibles et charger ceux qui s'appliquent (section « Étape 0 »).
- **Le dossier du mémoire (`docs/memoire/`) suit l'application (demande de l'utilisateur, 05/12/2026).** Après chaque changement, avant le commit, mettre à jour ce qu'il touche :
  - base (modèle, migration) : `generer_mld_mpd.py` (MLD, script SQL), images (`diagrammes.mjs`) ; à la main, le MCD (`sources/specs-mcd.mjs`, `04-MCD…`, règles de gestion, boucles), la correspondance MCD -> MLD (`generer_mld_mpd.py`), la vue d'ensemble des classes, les domaines des tables (`GROUPES`, `DOMAINES`) et les opérations (`OPS`) ;
  - fonction, écran, rôle ou route : cahier allégé (`01-…`), cas d'utilisation (`specs-cas-utilisation.mjs`, `02-…`), MOT si un processus change (`specs-mot.mjs`, `07-…`) ;
  - chiffres cités (tables, clés, migrations, tests, wilayas) : `01-…` et `README.md` du dossier ;
  - puis le Word (`generer_word.py`) et relire les images modifiées. Le test `tests/test_memoire_a_jour.py` échoue si le modèle change sans régénération.

## Commandes
- Backend : `cd backend && .venv/Scripts/python -m pytest -q` ; API : `uvicorn app.main:app --reload` (docs sur /docs).
- Migrations : `alembic upgrade head` ; référentiels + démo : `python -m app.seed` ; purge démo : `python -m app.seed --purge-demo`.
- Démonstration de soutenance (compte client fictif prêt, rejouable) : `cd backend && python -m app.demo_soutenance` ; déroulé : `docs/demo-soutenance.md` ; la purge démo le supprime aussi.
- Magasins OpenStreetMap -> brouillons + liste de visite : `python data/scripts/osm_overpass.py [--wilaya 13]` puis `cd backend && python -m app.import_osm [--wilaya 13 --csv ... --liste ...]` (rejouable ; `--dry-run`). La liste remplie se réimporte dans Admin > Import CSV.
- Wilayas et communes (69 wilayas, découpage de 2026) : `python data/scripts/build_geo_algerie.py [--cache DIR]` -> `data/seed/geo_algerie.json`, chargé par `python -m app.seed`.
- Modèle de référence : `python ml/train_baseline.py [--target part] [--corpus]` (exporte dans `ml/artifacts/`).
- Évaluation des variantes : `python ml/evaluate.py --model NOM=chemin --modes classifier,retrieval,full [--test data/test/oran_test.jsonl]` (résultats dans `ml/results/`). Le jeu de test d'Oran ne sert jamais à entraîner ni à régler un seuil ; les réglages se font sur `data/test/dev_fr_synthetique.jsonl`.
- Jeu d'entraînement commun (variantes A et B) : `python ml/build_training_set.py` puis `python ml/train_baseline.py --set` ; relecture d'étiquettes : `python ml/relecture_etiquettes.py tirer --source largus_forum` puis `mesurer <fichier.xlsx>`.
- Classifieur à deux niveaux (familles apprises sur L'Argus, fichier local hors git) : `python ml/train_family_reranker.py --alphas 0.25` ; le lanceur l'utilise s'il existe (`DALIL_CLASSIFIER_PATH`).
- Jeu de test L'Argus (104 vrais cas, privé, hors git) : `python ml/evaluate.py ... --test data/test_prive/largus_test.jsonl` ; ses résultats détaillés restent hors git.
- Vrais exemples L'Argus vérifiés (identifiants sans texte dans `data/largus/causes_verifiees.json`) : `python ml/extraire_causes_largus.py --verifiees` puis `train_baseline.py --exemples-reels data/processed/largus_causes_verifiees.jsonl --out <base>` et `train_family_reranker.py --base <base> --alphas 0.25` (voir `ml/README.md`).
- Techniconnexion (accord déclaré, écrit à archiver) : `DALIL_TECHNICONNEXION_AUTORISATION="..." python data/pipeline/run.py collect --sources techniconnexion --techniconnexion-dir <ml_ready>` ; vrais exemples : `extraire_causes_largus.py --source techniconnexion --verifiees` (contrôle de 39 cas dans `data/test_prive/techniconnexion_controle.jsonl`).
- CamemBERT (jeu Kaggle privé `dalil-camembert`, données nettoyées) : `python ml/kaggle/build_camembert_sets.py`, `kaggle_run.py dataset-camembert`, carnets `02_camembert_familles` / `02_camembert_pieces`, puis `python ml/assembler_deux_niveaux.py` (voir `ml/kaggle/README.md`).
- Jeu de test d'Oran : `python ml/oran_csv_to_jsonl.py fiches.csv [--check]` (protocole des essais : `docs/essais-oran.md`).
- Étape 7 sur Kaggle : `ml/kaggle/README.md` ; carnets générés par `python ml/kaggle/make_notebooks.py` (modifier ce script, pas les .ipynb) ; jeu d'affinage du modèle de langage : `python ml/build_llm_dataset.py`.
- Nouveau modèle français, professeur et élève (`ml/README.md`, dernière section) : `ml/preparer_discussions.py`, `preparer_mqa.py`, `preparer_anglais.py` -> `kaggle_run.py dataset-discussions` -> carnets `07_professeur_*` -> `ml/evaluer_professeur.py` -> `ml/preparer_eleve.py` -> `kaggle_run.py dataset-eleve` -> carnet `08_eleve` -> `ml/evaluer_eleve.py` -> `ml/assembler_melange.py` (fichier unique pour `DALIL_CLASSIFIER_PATH` ; en service : `ml/artifacts/melange_v5.joblib`, avec l'ancien modèle et `ml/artifacts/eleve/v2` et `av2` ; retour en arrière : `OLD_MODEL=1` dans `DEMARRER-DALIL.bat`). Textes, étiquettes et poids restent hors git ; les discussions « controle » ne s'entraînent jamais.
- Retours des utilisateurs (« Non, c'était telle pièce ») -> vrais exemples candidats à vérifier : `cd backend && python -m app.export_retours` (`data/processed/retours_dalil.jsonl`, hors git, données personnelles masquées).
- Frontend : `cd frontend && npm run dev` (le lanceur sert la version de production, construite si le code a changé : `node scripts/build-si-besoin.mjs && npm run start` ; `SITE_DEV=1` dans `DEMARRER-DALIL.bat` pour le mode développement) ; e2e : `cd frontend && npx playwright test` (téléphone simulé ; trouve seul `backend/.venv`).
- Vérification « comme un téléphone » contre un DALIL lancé (360 px, tactile, 3G, adresse Wi-Fi) : `cd frontend && TEL_URL=http://<ip>:3000 npx playwright test -c playwright.telephone.config.ts` (`docs/test-telephone.md`).
- Captures de l'interface pour une revue de design (360 px, clair et sombre, sur la base des tests) : `cd frontend && E2E_API_PORT=8100 E2E_WEB_PORT=3100 npx playwright test -c playwright.captures.config.ts` (sortie `test-results/captures/`). Principes de l'interface : en tête de `frontend/app/globals.css`.
- Audit de la quantité de texte, écran par écran (mots, premier écran, aides, captures) : `cd frontend && E2E_API_PORT=8100 E2E_WEB_PORT=3100 npx playwright test -c playwright.captures.config.ts audit-texte` (sortie `test-results/audit-texte/`). Règle : une phrase d'aide par bloc (15 mots au plus), liste vide en une ligne, rien de répété.
- Logo décliné (icônes, favicon, icônes masquables Android, iPhone, badge des notifications, aperçu des liens `og.png`) : `cd frontend && node scripts/icones.mjs` (à relancer si les SVG de `public/` changent) ; logo animé des chargements : `components/Logo.tsx`.
- Pipeline de données (étape 6) : `python data/pipeline/run.py all` (collecte, chargement, rapport ; `--sources`, `--limit`, `--refresh`) ; traduction : `run.py translate` sur Kaggle (`ml/kaggle/README.md`) ; tests : `cd backend && .venv/Scripts/python -m pytest -q ../data/pipeline/tests`.
- Sons de moteurs : `python ml/audio/telecharger_sons.py` (rejouable, `data/raw/audio/`, hors git) puis `python ml/audio/assembler_sons.py` (`data/processed/sons/` : extraits de 5 s, manifeste, découpage par fichier d'origine) ; licences dans `data/SOURCES.md` (usage interne).
- Modèle général des sons (facultatif, `ml/artifacts/sons/sons_onnx/`) : carnet Kaggle `06b_sons_A` (méthode A retenue) puis `backend/.venv/Scripts/python ml/audio/exporter_sons_onnx.py` (assemble l'ONNX et le contrôle contre Kaggle ; demande le paquet `onnx`).
- Ajouter une source de données : skill de projet `ajouter-source-donnees` (`.claude/skills/`).
- DALIL en ligne depuis le PC (tunnel Cloudflare gratuit, adresse https qui change à chaque lancement, données fictives) : `DALIL-EN-LIGNE.bat`.
- Application Android (Capacitor, `mobile/`, notice `mobile/README.md`) : `cd mobile && npm run apk` -> `DALIL-essai.apk` (adresse demandée au premier lancement) ; version à adresse fixe : `DALIL_APP_URL=https://... npm run apk`. Java 21 et SDK Android dans `%USERPROFILE%\Android` ; icônes : `node scripts/icones-android.mjs`.
- Sécurité (`docs/securite.md`) : tests `cd backend && .venv/Scripts/python -m pytest -q tests/test_securite.py` ; dépendances `python -m pip_audit -r requirements.txt` et `npm audit --omit=dev` ; code `python -m bandit -q -r app -ll` ; administrateurs `python -m app.comptes_admin --liste | --phone 05... --admin | --retirer | --reset-2fa | --deconnecter`. Serveur : `sudo deploy/durcir-serveur.sh` (une fois). Reste à faire : liste en haut de `docs/securite.md`.
- Dossier du mémoire (cahier allégé, UML, MCD, MLD, MPD, MOT ; index `docs/memoire/README.md`) : après une migration, `cd backend && .venv/Scripts/python ../docs/memoire/sources/generer_mld_mpd.py`, puis `node docs/memoire/sources/diagrammes.mjs` et `python docs/memoire/sources/generer_word.py`.
- Tout : `docker compose up --build`.

## Carte du code
- `backend/app/security.py` : jetons (version, révocation, `mfa`), double authentification TOTP, limiteurs (par adresse, global, blocage par numéro), journal `security_event` ; couche de sécurité de l'API dans `main.py` (en-têtes, taille, limite globale) ; en-têtes et CSP du site dans `frontend/next.config.mjs`. Règles et plan de réponse : `docs/securite.md`.
- `backend/app/services/shop_onboarding.py` : inscription des magasins (horaires et « ouvert maintenant », recherche d'adresse Nominatim, fiches proches à revendiquer, doublons) ; plan du côté magasin : `docs/plan-espace-magasin.md`.
- `backend/app/clock.py` et `frontend/lib/day.ts` : date du jour en Algérie ; ne jamais écrire `date.today()` ni `toISOString()` pour « aujourd'hui ».
- `backend/app/services/shop_merge.py` : fusion de deux fiches (toute table liée à `shops` suit, y compris une table future).
- `backend/app/services/diagnosis/safety.py` : règles de danger (feu, carburant, « ne roulez pas »), fausses alertes ; toute règle nouvelle s'essaie sur des phrases jamais vues.
- `backend/app/services/diagnosis/signs.py` : pannes reconnues à leurs mots (champ « signs » de `data/seed/faults.json`, indispensable aux pannes que le classifieur n'a pas apprises) et textes qui parlent d'autre chose qu'une voiture ; fautes et darija : `darija.py`.
- `frontend/components/AllShops.tsx` : page « Magasins » sans pièce choisie (l'onglet y mène les clients ; gérants et équipe vont à l'espace magasin). Textes au pluriel : `{n:singulier|pluriel}` dans `frontend/messages/*.json` (`lib/i18n.ts`) ; langue du serveur : `components/LangProvider.tsx`.
- `backend/app/services/media.py` : photos des produits et des devantures (JPEG seulement, métadonnées et position GPS retirées, `data/uploads/` hors git).
- `backend/app/routers/mechanic.py` : compte mécanicien (voitures des clients avec le prénom seulement, historique des diagnostics et demandes de pièces, garage = fiche « garage » de l'espace magasin) ; écrans `app/mecanicien/`, `lib/mechanic.ts`.
- `backend/app/services/second_opinion.py` (routeur `opinions`) : deuxième avis d'un mécanicien sur un diagnostic (mécaniciens dont le garage est vérifié, de la wilaya du client, toutes les wilayas après 24 h, le premier qui répond l'emporte, ni nom ni numéro du client), exporté en vrais exemples candidats par `app.export_retours` ; écrans `components/SecondOpinion.tsx`, `MechanicOpinions.tsx`.
- `backend/app/routers/used_car.py` : « Vérifier une voiture d'occasion » (`/occasion`, points de `data/seed/occasion.json`, entretiens dépassés, rappels). `services/seasons.py` : rappels de saison (`data/seed/saisons.json`). Carnet à imprimer en PDF : `GET /me/vehicles/{id}/booklet`, page `app/compte/carnet/[id]`. Lecture à voix haute : `components/ReadAloud.tsx`.
- `backend/app/services/ratings.py` (routeur `ratings`) : notes en étoiles et avis (avis vérifié après un vrai contact, réponse et signalement du magasin, masquage par l'administrateur, poids léger dans le classement à partir de 3 avis vérifiés) ; écrans `components/ShopRatings.tsx`, `ShopRatingsStaff.tsx`, `AdminRatings.tsx`, `Stars.tsx`.
- `backend/app/services/shop_stats.py` : statistiques du magasin (apparitions et vues une fois par client et par jour, contacts, demandes et délai, recherches à moins de 10 km), badge « Répond vite ».
- `backend/app/services/engine_sound.py` (routeur `sound`) : son du moteur, empreinte de la voiture en bon état puis contrôle (aucun enregistrement gardé) ; écran `components/EngineSound.tsx`, enregistrement WAV `lib/recorder.ts`. Sur l'accueil, « Faire écouter le bruit » (`components/SoundInput.tsx`, `POST /diagnosis/sound`) : le bruit reconnu part avec le diagnostic (`services/diagnosis/sounds.py`, table `data/seed/engine_sounds.json`).
- `backend/app/services/fuel.py` et `expenses.py` : pleins et consommation réelle (plein à plein, hausse anormale) ; bilan des dépenses par voiture (carnet, papiers, pleins).
- `backend/app/services/part_holds.py` (routeur `holds`) : pièce mise de côté (le magasin voit le prénom et un code de retrait, jamais le numéro).
- `backend/app/services/push.py` (routeur `push`) et `backend/app/notifications.py` : notifications Web Push (envois immédiats ; rappels du jour `python -m app.notifications`, une seule fois chacun) ; clés : `python -m app.push_keys`.
- `backend/app/services/garages.py` : aussi `roadside` (« En panne sur la route », page `/panne`) ; un dépanneur est un garage avec la spécialité `depannage`.
- `backend/app/services/maintenance.py` : entretien des voitures du client (référentiel indicatif `data/seed/maintenance.json`, le carnet du constructeur fait foi).
- `backend/app/services/garages.py` : spécialités des garages et classement des mécaniciens après un diagnostic.
- `backend/app/services/recalls.py` : rappels des constructeurs (RappelConso) pour le modèle d'une voiture du client.
- `backend/app/services/price_history.py` et `price_watch.py` : historique des prix (écrit à chaque changement) et prix suivis.
- `backend/app/services/vehicle_papers.py` et `vehicle_transfer.py` : contrôle technique et assurance ; carnet transmis à la revente.
- `backend/app/services/geo.py`, `frontend/lib/territoire.ts`, `components/WilayaCommune.tsx` et `WilayaLine.tsx` : tout le territoire (wilaya et commune obligatoires à l'inscription, carte ouverte sur la wilaya de l'utilisateur, listes filtrées par wilaya sans GPS).
- `frontend/lib/position.ts` et `components/LocationAsk.tsx` : position lue automatiquement (autorisation demandée une fois, carte sur l'accueil), listes du plus près au plus loin (`/shops/recommend?sort=near|price`), lien « Itinéraire » Google Maps (`directionsUrl`).
- `backend/app/services/recommendation.py` : score des magasins, et `offers` (meilleure offre de chaque magasin pour comparer les prix) (section 6.4), fonction pure `score_shop` testée par 10 scénarios.
- `backend/app/services/diagnosis/pipeline.py` : chaîne de diagnostic (normalisation, recherche, classifieur, modèle de langage, sûreté, questions de précision, niveaux de référence).
- `backend/app/routers/` : `public` (véhicules, pièces, OBD, diagnostic), `shops` (recommandation, espace magasin, contacts, retours, demandes), `auth` (inscription et connexion par mot de passe, type de compte, wilaya et commune, profil ; code SMS gardé pour plus tard), `account` (voitures du client au matricule unique, signalements, historique), `team` (équipe d'un magasin : réservée au gérant, aucune route d'administration ; accès dans `services/shop_team.py`), `admin`.
- `data/seed/` : référentiels JSON ; `data/scripts/` : OSM Overpass, OBDex.
- `data/pipeline/` : `sources/` (un module par source + registre des licences), `taxonomy_map.py` (texte -> famille de pièce), `translate.py`, `load.py` (base de connaissances + `data/processed/train/`), `run.py`. Fiches des sources : `data/sources/<id>.md`.
