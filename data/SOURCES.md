# Registre des sources de données

Règle du projet : **aucune donnée externe n'entre dans le dépôt ou la base sans une ligne ici**,
avec sa licence. `knowledge_chunks.license` est obligatoire en base.

| Source | Fichier / script | Licence | Statut | Remarques |
| --- | --- | --- | --- | --- |
| Fiches de pannes DALIL | `seed/faults.json` | Propriétaire DALIL | En base | Rédigées par l'équipe ; à relire par un mécanicien partenaire |
| Exemples d'amorçage du classifieur | `seed/diagnosis_examples_fr.jsonl` | Propriétaire DALIL | En base / entraînement | **Synthétiques**, rédigés pour valider le code (428 depuis le 18/11/2026, au moins 9 par panne, registres variés). Ne servent pas à l'évaluation du mémoire |
| Lexique darija → français | `backend/app/services/diagnosis/darija.py` | Propriétaire DALIL | En production | Rédigé par l'équipe le 18/11/2026 (lettres latines et arabes). **À faire relire et enrichir par des locuteurs d'Oran** |
| Cas de démonstration | `seed/demo_cases.json` | Propriétaire DALIL | Tests | Critère de l'étape 8 ; ne remplacent pas le jeu de test figé d'Oran |
| Codes OBD-II (amorce) | `seed/dtc_fr.json` | Propriétaire DALIL (définitions génériques SAE J2012 reformulées) | En base | 47 codes courants |
| Taxonomie des pièces | `seed/part_categories.json` | Propriétaire DALIL | En base | Synonymes à enrichir (darija en V2) |
| Voyants du tableau de bord -> pannes types | `seed/warning_lights.json` | Propriétaire DALIL | Diagnostic | 14 voyants (dont ABS, airbag, pneus, ESP depuis le 03/12/2026), fixe ou clignotant ; rédigé par l'équipe, à relire par un mécanicien partenaire |
| Traduction arabe du contenu du serveur | `seed/traductions_ar.json` | Propriétaire DALIL | Réponses de l'API en arabe | Pannes, questions, pièces (nom français gardé entre parenthèses), conseils, entretien, spécialités, 47 codes OBD ; rédigée par l'équipe le 03/12/2026, à relire par un locuteur et un mécanicien |
| Référentiel véhicules | `seed/vehicles.json` (construit par `scripts/build_vehicles.py`) | Propriétaire DALIL | En base | 44 marques, 260 modèles, 467 motorisations depuis le 18/11/2026 : modèles initiaux de l'équipe, modèles d'au moins 100 annonces Ouedkniss (motorisations et années observées dans les annonces), utilitaires et modèles anciens de l'ONS. Entrées `a_verifier` à confirmer par les magasins enquêtés |
| Statistiques de marché Ouedkniss | `market/ouedkniss_modeles.json` (`scripts/ouedkniss_stats.py`) | Agrégats d'une collecte sous autorisation déclarée (voir la ligne Ouedkniss) | Dépôt | Nombre d'annonces par modèle (Algérie, Oran), années, motorisations citées. Aucune annonce individuelle |
| Wilayas et communes d'Algérie (découpage de 2026 : 69 wilayas) | `seed/geo_algerie.json` (construit par `scripts/build_geo_algerie.py`, Overpass) | ODbL — attribution « © contributeurs OpenStreetMap » | En base depuis le 05/12/2026 | 69 wilayas (noms français et arabes, cadre de carte) et 1 538 communes sur 1 541 (3 absentes d'OpenStreetMap), code ONS, centre de la commune. Wilaya de rattachement selon la carte d'OpenStreetMap (nouvelle wilaya prioritaire). Remplace `seed/geo_oran.json`, gardé sous `seed/geo_oran_ancien.json` pour recoder une fois les communes d'Oran des bases existantes |
| Magasins de démonstration | `seed/demo_shops.json` | — | En base (`is_demo`) | **Fictifs**. Purge : `python -m app.seed --purge-demo` |
| OpenStreetMap (`shop=car_parts`, `car_repair`, `tyres`) | `scripts/osm_overpass.py` → `raw/osm_oran.csv` | ODbL — attribution « © contributeurs OpenStreetMap » | Collecté le 17/11/2026 ; vérifié identique et importé le 18/11/2026 en 62 brouillons (`python -m app.import_osm`), liste de visite `data/terrain/liste_visite_osm.xlsx` | Wilaya d'Oran : 62 lieux (23 magasins de pièces, 33 garages, 6 pneus), 11 avec téléphone. Liste de visite, pas un annuaire. Redistribuer la base des magasins imposerait l'ODbL à sa partie OSM |
| OpenStreetMap, recherche d'adresse (Nominatim) | `backend/app/services/shop_onboarding.py` (`GET /geo/geocode`, comptes connectés) | ODbL — attribution « © contributeurs OpenStreetMap » ; règles d'usage de Nominatim respectées (une requête par seconde au plus, identifiant d'application, résultats gardés en mémoire) | Depuis le 27/11/2026 (inscription des magasins) | Seule l'adresse tapée par un magasin est envoyée, limitée à la wilaya d'Oran ; aucune donnée sur l'utilisateur. Rien n'est stocké hors de la fiche du magasin (position choisie par lui) |
| ONS, parc national automobile au 31/12/2020 et immatriculations du 2e semestre 2019 | `market/ons_parc_2020.json` | Publication statistique publique de l'ONS, reprise avec citation de la source | Recopié le 17/11/2026 | Chiffres agrégés seulement (marques, âge, énergie, wilaya d'Oran). Sert à prioriser le référentiel véhicules : `docs/etude-marche-algerie.md` |
| Forum Techniconnexion (`techniconnexion`) | `pipeline/sources/techniconnexion.py` ← fichiers JSONL de la collecte de l'équipe (hors dépôt) | Accord des administrateurs de Techniconnexion (DALIL_TECHNICONNEXION_AUTORISATION) : **accord déclaré par l'utilisateur le 27/11/2026 (usage par des modèles d'IA compris), écrit à obtenir** ; aucune licence, `robots.txt` « ai-train=no » ; jeu Kaggle privé | Collecte terminée (30 421 discussions, 276 179 messages) ; lue le 27/11/2026 | [Fiche](sources/techniconnexion.md). Citations, mentions du forum et sujets hors panne retirés ; auteurs anonymisés ; données hors git |
| Forum L'Argus, pannes (`largus_forum`) | `pipeline/sources/largus.py` ← base SQLite de la collecte de l'équipe (hors dépôt) | Accord de L'Argus (DALIL_LARGUS_AUTORISATION) : **accord déclaré par l'utilisateur le 24/11/2026, confirmation écrite à archiver** ; pas de licence ouverte | Collecte terminée (99 779 discussions, 400 801 messages) ; module corrigé sur la vraie base et lu le 24/11/2026 | [Fiche](sources/largus_forum.md). Auteurs anonymisés ; texte = question seule ; étiquette par la solution, les réponses ou la question (`label_quality`) |
| Ouedkniss (annonces de vente de voitures) | collecte de l'utilisateur, hors dépôt : `Desktop/WebScraping/output/` ; anonymisée par `scripts/anonymiser_ouedkniss.py` → `output/ouedkniss_anonymise/` | CGU, article 9 : extraction soumise à « autorisation, écrite, préalable ». **Autorisation déclarée par l'utilisateur le 18/11/2026 (accord oral) ; confirmation écrite à obtenir et à archiver** | Collectée le 18/11/2026 (246 617 annonces), anonymisée | Champs vendeur retirés (identifiant, pseudonyme, lien, photo), identifiant d'annonce remplacé par une empreinte, 394 numéros, 3 e-mails, 24 liens, 14 comptes masqués dans les textes. Usage : **statistiques agrégées seulement** (référentiel véhicules), jamais d'annonce individuelle dans DALIL. Fichiers bruts à supprimer par l'utilisateur |
| OBDex | `scripts/import_obdex.py` | CC0 | Script prêt | Traduction FR à produire et relire (200 échantillons) |
| NHTSA, plaintes (`nhtsa_complaints`) | `pipeline/sources/nhtsa.py` | Domaine public (US) | Collectée, à traduire | [Fiche](sources/nhtsa_complaints.md). Anglais, marché US ; 6 modèles proches du parc algérien |
| NHTSA, rappels (`nhtsa_recalls`) | `pipeline/sources/nhtsa.py` | Domaine public (US) | Collectée, à traduire | [Fiche](sources/nhtsa_recalls.md) |
| DVSA MOT, Royaume-Uni (`mot_uk`) | `pipeline/sources/mot.py` | Open Government Licence v3.0 | Collectée, en base | [Fiche](sources/mot_uk.md). Données codées : taux d'échec par modèle et famille de pièces |
| RappelConso (`rappelconso`) | `pipeline/sources/rappelconso.py` | Licence Ouverte v2.0 (Etalab) | Collectée, en base | [Fiche](sources/rappelconso.md). Rappels de sécurité en français ; depuis le 28/11/2026, aussi montrés au client pour le modèle de ses voitures (« rappel possible », source citée, lien vers la fiche officielle) |
| Stack Exchange Mechanics (`stackexchange_mechanics`) | `pipeline/sources/stackexchange.py` | CC BY-SA 4.0 | Collectée, à traduire | [Fiche](sources/stackexchange_mechanics.md). Export du 31/12/2024, antérieur à juin 2025 |
| CVFFAD, Chine (`cvffad`) | `pipeline/sources/cvffad.py` | CC BY 4.0 | Collectée, à traduire | [Fiche](sources/cvffad.md). **Synthétique** (textes générés, flottes de camions anonymisées) : ne couvre pas les marques chinoises du parc algérien |
| NHTSA, plaintes 2020 à 2026 (fichiers complets) | `ml/preparer_anglais.py` ← `raw/nhtsa/flat/` | Domaine public (US) | Entraînement de l'élève (25/12/2026) | Seulement les plaintes qui racontent une réparation ou un diagnostic. Le professeur en tire la pièce et réécrit les symptômes en français : textes produits par un modèle, moins comptés, jamais utilisés pour mesurer |
| MQA, partie largus.fr (Hugging Face `clips/mqa`) | `ml/preparer_mqa.py` → `raw/mqa/largus_absents.jsonl` | CC0 pour le corpus ; textes couverts par l'accord déclaré de L'Argus | Entraînement de l'élève (25/12/2026) | 3 083 discussions absentes de notre base. Les autres forums français du corpus sont exclus (voir plus bas) |
| Modèle « professeur » Gemma 4 26B-A4B (`unsloth/gemma-4-26B-A4B-it-qat-GGUF`) | `ml/kaggle/professeur.py` | Apache 2.0 | Étiquetage (25/12/2026) | Lit les discussions sur Kaggle (jeu privé, textes anonymisés). Essayés aussi : Qwen4-35B-A3B et Qwen3.8-27B, Apache 2.0 |
| Modèles « élèves » CamemBERT v2 et CamemBERTa v2 (`almanach/camembertv2-base`, `almanach/camembertav2-base`) | `ml/kaggle/eleve.py` | MIT | En service (25/12/2026) | Affinés sur nos données ; poids hors git |
| Modèles multilingues `intfloat/multilingual-e5-base` et `-large`, `jhu-clsp/mmBERT-base` (Hugging Face) | `ml/kaggle/eleve.py` | MIT | Essais (01/01/2027) | Poids hors git |
| `almanach/camembert-large` | `ml/kaggle/eleve.py` | non indiquée sur la fiche du modèle | Essai seulement (01/01/2027), non retenu | À vérifier avant tout autre usage |
| `nasrellahkharroubi/DarijaDZ_Encoder` (encodeur de la darija algérienne) | `ml/kaggle/eleve.py` | CC BY 4.0 | Essai (02/01/2027) | Citer l'auteur si le modèle est retenu |
| Phrases de pannes réécrites en darija et en arabe par Gemma 4 | `ml/preparer_darija.py`, `ml/kaggle/expert_gpu.py` | mêmes accords que les forums d'origine | Entraînement (02/01/2027) | **Écrites par un modèle**, à faire relire par un locuteur ; hors git |

Pipeline complet, rejouable : `python data/pipeline/run.py all` (voir `data/processed/report.md`).

## Sons de moteurs et de bruits (04/12/2026)

Téléchargés par `python ml/audio/telecharger_sons.py` dans `data/raw/audio/` (hors git), rassemblés par
`python ml/audio/assembler_sons.py` (`data/processed/sons/`, hors git). Téléchargement de toutes les sources décidé par
l'utilisateur le 04/12/2026. **Usage interne** = entraînement et mesures seulement, jamais republié ni livré avec DALIL.

| Source | Contenu | Licence | Usage |
| --- | --- | --- | --- |
| Revix Engine Knock (Kaggle `arindaemmanuel/revix-engine-knock-complete-dataset`) | 1 199 sons, moteurs sains et cliquetis **ajouté artificiellement** | Apache 2.0 | libre (entraînement seulement) |
| AI Mechanic (Kaggle `eoinedge/...`) | Un moteur BMW : normal, prise d'air, bouchon d'huile ouvert, bruit de fond | Apache 2.0 | libre |
| Car Diagnostics (Kaggle `malakragaie/car-diagnostics-dataset`) | ~1 400 sons : freins, ralenti (huile, direction, courroie), démarrage (allumage, batterie) | **inconnue** (YouTube, Pond5) | interne |
| Moteurs au téléphone (Hugging Face `RashmiKarunarathne/MyDataSet`) | 321 sons : sain, ratés, courroie, poussoirs | **aucune** | interne |
| Jeu « villes inclusives » (GitHub `amrrashed/...`) | ~30 pannes variées (un enregistrement chacune) et bruits de rue | **aucune** (YouTube) | interne (test seulement) |
| FSD50K (Hugging Face `Fhrozen/FSD50k`, catégories utiles) | 4 475 extraits : moteur, ralenti, démarrage, voiture, vent, paroles, circulation | CC0 / CC BY / CC BY-NC selon le son | interne |
| ESC-50 (GitHub `karolpiczak/ESC-50`) | 2 000 sons courants dont 40 « moteur » | CC BY-NC | interne |
| UrbanSound8K (Zenodo 1203745), classes moteur au ralenti et bruits de rue | | CC BY-NC 4.0 | interne |
| AudioSet (Google ; extraits YouTube de 10 s) | cliquetis moteur, ralenti, démarrage, accélération, couinement, cliquetis | étiquettes CC BY 4.0 ; son YouTube | interne |
| DCASE 2020 tâche 2, voiture miniature (Zenodo 3678171) | normal / anormal sur banc | CC BY-NC-SA 4.0 | interne (méthode seulement) |
| Roulements SUBF, roulements Ottawa (Kaggle) | défauts de roulements sur banc électrique | CC BY-NC-SA / CC0 | téléchargés, non utilisés (trop loin d'une voiture) |

Non téléchargés : OtoMobile (Northwestern, accès sur demande, à envoyer par l'utilisateur), Freesound (clé d'accès
à créer par l'utilisateur).

## Sources exclues

- **Reddit** (r/AskAMechanic interdit l'usage pour l'IA).
- **Google Maps** : aide à la visite seulement, pas de copie en base.
- **Ouedkniss**, forums (Planète Renault…) : pas de collecte automatique sans accord écrit.
- **Forums français du corpus MQA, examinés le 25/12/2026** : la licence CC0 du corpus ne vaut pas accord des sites.
  - Caradisiac / Forum-Auto (14 481 questions) : `robots.txt` refuse l'entraînement de modèles (`ai-train=no`, `tdm-reservation: 1`). Le plus utile des trois : demander un accord écrit, comme pour L'Argus.
  - L'Internaute (9 113 questions) : mentions légales qui interdisent l'usage pour entraîner une IA.
  - Auto-Evasion (946 questions) : site injoignable, conditions impossibles à vérifier.
- **TecDoc** : licence commerciale, après levée de fonds.
- **Hugging Face, examinés le 03/12/2026** (contenu lu, pas seulement la fiche) :
  - `zhengr/Automotive_Industry_Fault_Data_Set` (Apache-2.0, 1 400 lignes) : textes de réparation **en chinois** au format « extraction de triplets » (pièce, type de panne, symptôme), mêlés de matériel électrique non automobile ; ni étiquette de panne, ni marché proche. Écarté.
  - `cahlen/offline-practical-skills-qa-synthetic` (CC BY-SA 4.0) : questions générales d'entretien **générées par Llama-3-8B**, sans lien symptôme -> pièce. Écarté (synthétique, comme CJJones).
  - `Ichlibitiche/mechanicdb-obd2-repair-sample` (ODbL) : échantillon gratuit d'une base payante, 90 codes OBD et 326 réparations classées par probabilité, avec difficulté et coûts en dollars. Ne sert pas au classement des pannes ; au mieux, enrichir les fiches des codes OBD (attribution et partage à l'identique exigés par l'ODbL ; coûts jamais repris). Non intégré pour l'instant ; OBDex (CC0) couvre le même besoin.
  - Jeux de capteurs (EngineFaultDB, EngineAD, bus CAN ORNL) et sons (OtoMechanic) : pas de texte de conducteur. Hors sujet pour le diagnostic par description.
