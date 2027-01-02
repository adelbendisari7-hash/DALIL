# Modèles (étape 7)

| Variante (section 6.2) | État | Où |
| --- | --- | --- |
| A. TF-IDF + régression logistique | **Faite** : `train_baseline.py`, cible panne type ou famille de pièce (`--target part`), corpus traduit en option (`--corpus`) | Portable |
| B. Encodeur multilingue affiné (mmBERT, XLM-R, DziriBERT) | Carnet prêt : `kaggle/02_encodeur_fr.ipynb et 02_encodeur_enfr.ipynb`, export ONNX chargé par la chaîne (`OnnxEncoderClassifier`) | Kaggle, puis portable |
| C. Recherche + modèle de langage | Prête dans la chaîne (`mode=retrieval`) | Portable |
| D. Chaîne complète | Prête (`mode=full`) ; modèle de langage **affiné le 15/11/2026** (Qwen3-4B-Instruct-2507 + LoRA) : `kaggle/03_lora_llm.ipynb` (entraînement), `kaggle/04_fusion_gguf.ipynb` (évaluation, fusion, GGUF), servi par llama.cpp | Kaggle, puis portable |

Mode d'emploi Kaggle et mise en service : [`kaggle/README.md`](kaggle/README.md).

## Mesurer

```bash
python ml/evaluate.py --model A=ml/artifacts/baseline_tfidf_lr.joblib --modes classifier,retrieval,full
```

Mesures sur la famille de pièce : top-1, top-3, taux d'abstention (« je ne sais pas » sur une vraie panne),
taux de refus des entrées hors sujet, temps de réponse. Chaque passage écrit `results/<date>.md` (avec la liste
des erreurs) et ajoute une ligne à `results/historique.csv`.

## Premiers résultats (14/11/2026, jeux synthétiques, sans modèle de langage)

Ces chiffres **valident le code et guident les réglages** ; ils ne mesurent pas la qualité réelle. Le seul
chiffre à présenter dans le mémoire viendra du jeu de test figé d'Oran (`data/test/README.md`).

| Variante | Jeu | Top-1 | Top-3 | Abstention | Hors sujet refusé |
| --- | --- | ---: | ---: | ---: | ---: |
| A, classifieur seul | dev synthétique (50 + 5) | 88 % | 92 % | 6 % | 100 % |
| C, recherche seule (sans modèle de langage) | dev synthétique | 78 % | 88 % | 4 % | 80 % |
| D, chaîne complète (sans modèle de langage) | dev synthétique | 88 % | 94 % | 2 % | 100 % |
| D, chaîne complète | 20 cas de démonstration | 94 % | 100 % | 0 % | 100 % |

Détail : `results/20261114-1235-banc-etape7.md`.

## Variante D : modèle de langage affiné par LoRA (15/11/2026)

Qwen3-4B-Instruct-2507 chargé en 4 bits (nf4), adaptateurs LoRA r=16 sur toutes les projections (33 M paramètres
entraînés, 0,8 %), 1 passe sur 2 691 exemples, GPU T4 de Kaggle : 3 h 20. Perte d'entraînement 2,37 -> 1,15.
Adaptateur : `ml/artifacts/lora_adapter/` (hors dépôt, publié sur Kaggle comme jeu privé `dalil-lora-adapter`).

Validation (79 exemples tenus à l'écart, mêmes messages qu'en production : texte, passages, 6 candidats classés par
le modèle A) :

| Mesure | LoRA | Repère : 1er candidat (= modèle A seul) |
| --- | ---: | ---: |
| JSON valide | 79/79 (100 %) | |
| Aucune panne hors des candidats | 79/79 (100 %) | |
| Panne correcte en tête (top-1) | 50/79 (63 %) | 28/79 (35 %) |
| Panne correcte dans les 3 premières (top-3) | 69/79 (87 %) | |

Détail des réponses : `kaggle/_outputs/04_fusion_gguf/*-evaluation.json`. Erreur la plus fréquente : « batterie
faible » proposée à la place du démarreur ou de l'alternateur (symptômes de démarrage communs).

**Dans la chaîne, sur le portable** (15/11/2026, Q4_K_M servi par llama.cpp b12421 sur processeur, 12 fils ;
`ml/evaluate.py --modes retrieval,full`, détail : `results/20261115-1924-lora-q4.md`) :

| Variante | Jeu | Top-1 | Top-3 | Abstention | Hors sujet refusé | Temps moyen / p95 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| C, recherche seule, sans modèle de langage | dev (50 + 5) | 74 % | 78 % | 10 % | 60 % | 0,08 s |
| C, recherche + modèle affiné | dev | 76 % | 78 % | 10 % | 60 % | 24 s / 46 s |
| C, recherche seule, sans modèle de langage | 20 cas de démo | 59 % | 77 % | 6 % | 100 % | 0,08 s |
| C, recherche + modèle affiné | 20 cas de démo | **82 %** | 88 % | 6 % | 100 % | 20 s / 36 s |
| D, chaîne complète, sans modèle de langage | dev | 86 % | 94 % | 6 % | 100 % | 0,09 s |
| D, chaîne complète + modèle affiné | dev | 86 % | 94 % | 6 % | 100 % | 21 s / 35 s |
| D, chaîne complète, sans modèle de langage | 20 cas de démo | 94 % | 100 % | 0 % | 100 % | 0,09 s |
| D, chaîne complète + modèle affiné | 20 cas de démo | 88 % | 100 % | 0 % | 100 % | 20 s / 27 s |

Lecture :
- **Sans classifieur (C), le modèle affiné apporte beaucoup** : +23 points de top-1 sur les cas de démo. Il sait
  choisir la bonne panne parmi les candidats que la recherche lui donne.
- **Avec le classifieur (D), il n'apporte rien sur ces jeux** (une erreur de plus sur 17 cas de démo). Ces jeux ont été
  écrits par l'équipe dans le vocabulaire des exemples d'amorçage : le classifieur A y est déjà à 86-94 %, il reste peu
  à gagner. Le jeu de test d'Oran, écrit par des automobilistes, dira si le modèle aide sur des textes réels.
- **Temps de réponse : 20 s en moyenne, 35 à 46 s au 95e centile**, contre 0,1 s sans modèle de langage. L'exigence
  de la section 10 (moins de 10 s) n'est pas tenue sur ce portable. Le temps se partage à parts égales entre la lecture
  du message (1 000 à 1 500 jetons à ~40 jetons/s) et l'écriture de la réponse (~180 jetons à 5-7 jetons/s). Pistes,
  à trancher à l'étape 8 : message plus court (moins de passages), réponse plus courte, ou modèle de langage réservé
  au mémoire et chaîne sans modèle de langage pour la démonstration.

**Prudence** : les étiquettes de validation viennent de la correspondance par mots-clés de l'étape 6 (textes NHTSA et
Stack Exchange traduits), pas d'un mécanicien. Le chiffre à présenter reste celui du jeu de test d'Oran, chaîne
complète, mesuré par `evaluate.py` une fois le GGUF servi par llama.cpp sur le portable.

## Étape 8 : recherche hybride et chaîne complète (16/11/2026)

Recherche hybride = mots-clés + vecteurs Qwen3-Embedding-0.6B, fusionnés par rangs réciproques, puis passages
reclassés par bge-reranker-v2-m3 (20 le 16/11 ; 10 en int8 depuis le 17/11). Garde-fou « est-ce une panne ? » sur la ressemblance vectorielle avec les fiches
(seuil 0,487 ; pannes >= 0,492, hors-sujet <= 0,482 : marge mince, réglée sur des jeux écrits par l'équipe).
Détails : `results/20261116-0000-hybride-garde-vecteurs.md`, `results/20261116-0054-lora-q8-hybride.md`.

| Chaîne complète (D) | Jeu | Top-1 | Top-3 | Hors sujet refusé | Temps moyen |
| --- | --- | ---: | ---: | ---: | ---: |
| Mots-clés, sans modèle de langage | dev | 86 % | 94 % | 100 % | 0,09 s |
| Hybride, sans modèle de langage (20 passages, float32) | dev | **92 %** | **98 %** | 100 % | ~20 s (voir correction) |
| **Hybride, reclassement int8, 10 passages x 256 jetons (réglage retenu le 17/11)** | dev | 90 % | 96 % | 100 % | **4,9 s (p95 6,7 s)** |
| Hybride + modèle affiné q8_0 | dev | 88 % | 96 % | 100 % | 63 s |
| Mots-clés, sans modèle de langage | démo (17) | 94 % | 100 % | 100 % | 0,09 s |
| Hybride, sans modèle de langage (20 passages, float32) | démo | 88 % | 100 % | 100 % | ~20 s (voir correction) |
| **Hybride, reclassement int8, 10 x 256 (réglage retenu)** | démo | 88 % | 100 % | 100 % | **3,5 s (p95 4,7 s)** |
| Hybride + modèle affiné q8_0 | démo | 77 % | 94 % | 100 % | 56 s |

Lecture honnête :
- La recherche hybride améliore le jeu dev (+6 points de top-1) et garde 100 % de refus des hors-sujets.
- **Le modèle affiné q8_0 *dégrade* la chaîne sur ces jeux** (92 -> 88 % dev, 88 -> 77 % démo) et coûte ~1 minute
  par diagnostic sur le portable (processeur seul). Le classifieur y est déjà très bon ; le modèle de langage
  réordonne parfois à tort. Écart faible (1 à 2 cas) mais constant dans le même sens.
- Le modèle a été entraîné avec des passages issus de la recherche par mots-clés ; la recherche hybride lui en donne
  d'autres (décalage de distribution). Piste : régénérer le jeu d'entraînement avec la recherche hybride.
- Décision du 17/11/2026 : **modèle de langage désactivé par défaut** (`USE_LLM=1` dans `DEMARRER-DALIL.bat` pour le
  réactiver le temps d'une mesure) : il ne gagne pas en précision et ne tient pas les 10 s. Le chiffre à présenter
  reste celui du jeu de test d'Oran.

**Correction du 17/11/2026 (deux défauts trouvés en essayant le site sur le portable).**
- *Temps de réponse.* Les « 16-18 ms » du 16/11 étaient faux : mesurés sur des questions déjà en cache. Le
  reclassement de 20 passages x 512 jetons en float32 prend en réalité 15 à 24 s par question nouvelle sur le
  processeur du portable. Réglage retenu (`rerank_pool=10`, `rerank_max_len=256`, `rerank_int8=True` dans
  `backend/app/config.py`) : 2,9 s pour le reclassement, 3,5 à 4,9 s par diagnostic, pour 2 points de moins sur le
  jeu dev (`results/20261117-1542-hybride-int8-10x256-vecteurs-repares.md`).
- *Vecteurs des fiches perdus.* `python -m app.seed`, relancé à chaque démarrage par le lanceur, supprimait et recréait
  les 88 fiches de l'équipe : nouveaux identifiants, et leurs vecteurs (rangés par identifiant) ne les retrouvaient
  plus. Effet : le garde-fou vectoriel ne répondait plus, et « le prix du carburant a encore augmenté » passait pour
  une panne. Corrigé de deux façons : le seed met à jour les fiches en place (identifiants stables), et la recherche
  recalcule elle-même les vecteurs des fiches qui en manquent (`DenseIndex.ensure_reference`, ~20 s une seule fois).
- *Démarrage.* Les modèles sont chargés dès le démarrage de l'API (`app.main.warmup`, ~1 min en arrière-plan), et la
  partie recherche et classifieur est protégée par un verrou : sans lui, deux diagnostics simultanés pendant la
  construction des index échouaient (`NotFittedError`, 12 fois sur 15 dans `tests/test_concurrence.py`).

## Qualité des réponses sur des textes écrits comme à Oran (18/11/2026)

Les jeux dev et démo sont en français propre ; les automobilistes d'Oran écrivent avec des fautes, en style SMS, en
darija (lettres latines ou arabes). Deux jeux synthétiques mesurent cet écart (`data/test/README.md`) : l'audit (48 cas,
a servi à régler) et le contrôle (20 cas écrits avant les corrections, jamais utilisés pour les écrire).

| Bonne pièce dans les 3 premières (top-3), mode hybride | Avant | Lexique darija | + 2 fiches, 255 exemples, règle hors sujet |
| --- | ---: | ---: | ---: |
| Audit (réglage) | 56 % | 78 % | **89 %** |
| Contrôle (jamais vu) | 38 % | 94 % | **100 %** |
| Dev (français propre) | 96 % | 96 % | **98 %** |
| Démo | 100 % | 100 % | **100 %** |
| « Je ne sais pas » à tort (audit) | 42 % | 20 % | **7 %** |
| Hors sujet refusé (tous les jeux) | 67 à 100 % | 75 à 100 % | **100 %** |

Ce qui a été changé :
1. **Lexique darija → français** (`diagnosis/darija.py`, section 6.1 du cahier, étape 1). Tournures négatives (« ma tdemarich »),
   verbes de symptômes (« ysakhen », « ysoni », « tfargh »), arabe avec article et préfixes (« الموتور يسخن »). Toute la chaîne
   reçoit du français ; la page de résultat affiche « Nous avons compris : … ».
2. **Deux fiches de pannes manquantes** : ampoule ou feu grillé, ralenti instable ou calage au ralenti.
3. **255 nouveaux exemples d'entraînement** (173 -> 428, au moins 9 par panne) ; validation croisée du classifieur :
   top-1 59 % -> 72 %.
4. **Règle hors sujet** : prix, achat, vente, permis, salutations, sans symptôme ni pièce citée -> « je ne sais pas »
   (« combien coûte le gasoil » passait pour une panne).

Prudence : audit, contrôle et lexique ont le même auteur ; le chiffre du mémoire reste celui du jeu de test d'Oran.
Restent mal traités : « fumée noire et ça consomme », « ça s'éteint tout seul en route », « tak tak en tournant le volant »
(rotules au lieu de cardans), et l'arabe au-delà du vocabulaire courant.

## Ce que le banc a déjà appris (matière pour le mémoire)

- **Ajouter des sources affaiblit la détection du hors-sujet.** Après le chargement des 1 800 rappels RappelConso,
  « comment changer le mot de passe de mon compte » passait pour une panne (mots communs avec les fiches de rappel).
  Correction : le domaine se juge sur les fiches de référence seulement (`DOMAIN_SOURCES`), seuil réglé sur le jeu dev.
- **Une recherche qui trouve peu ne doit pas peser lourd.** Normaliser la recherche donnait 100 % à un seul passage
  lointain. Le poids de la recherche suit maintenant la similarité du meilleur passage (`RET_FULL_SIM`).
- **Limite de la variante A** : la similarité par fragments de caractères ne sépare pas proprement une vraie panne
  (similarité 0,135) d'une phrase hors sujet au vocabulaire automobile (« le prix du carburant », 0,181). C'est
  l'argument pour les vecteurs multilingues (Qwen3-Embedding, BGE-M3) et l'encodeur affiné de la variante B.

## Données d'entraînement

| Source | Exemples (texte → pièce) | État |
| --- | ---: | --- |
| Amorçage synthétique (`data/seed/diagnosis_examples_fr.jsonl`) + fiches | 173 + 147 | En français |
| Corpus de l'étape 6 (`data/processed/train/`) | 8 934 (NHTSA, Stack Exchange, CVFFAD) | En anglais et chinois : à traduire sur Kaggle |
| Jeu d'affinage du modèle de langage (`build_llm_dataset.py`) | 156 + 17 aujourd'hui, ~3 000 après traduction | Format identique aux appels de production |
- **Affiner un modèle de 4 milliards de paramètres sur un GPU T4 gratuit (leçons de la nuit du 14 au 15/11/2026).**
  Le T4 ne gère pas le bfloat16, que TRL active par défaut et réimpose aux adaptateurs : il faut demander fp16 et
  remettre les adaptateurs en float32 *après* la construction du `SFTTrainer`. Kaggle fournit deux T4 : le modèle
  réparti sur les deux attend sans cesse, et `SFTTrainer` refuse `DataParallel` ; on n'en montre qu'un
  (`CUDA_VISIBLE_DEVICES=0`). Sans ces réglages, 5 h de calcul sans une étape terminée ; avec, 3 h 20 pour la passe
  complète. Le carnet 03 a aussi un budget de temps (arrêt propre à 3 h 30, adaptateur sauvegardé), et le carnet 04
  reprend un adaptateur déjà entraîné pour ne pas tout refaire si la conversion échoue.
- **Évaluer en mode génération.** Juste après l'entraînement (gradient checkpointing actif, donc sans cache, et
  réponses limitées à 300 jetons), 50 s par réponse et 0 JSON valide sur 36. Sur le même adaptateur rechargé en mode
  `eval()`, avec cache et 512 jetons : 30 s par réponse sur T4 en 4 bits, 79/79 JSON valides. Les deux changements
  ont été faits ensemble ; on ne sait pas lequel des deux explique le 0/36.

## L'Argus et le classifieur à deux niveaux (24/11/2026)

**Relecture de 200 étiquettes** de L'Argus, par Claude, sans voir le niveau de confiance (`ml/relecture_etiquettes.py`,
`results/20261124-0900-relecture-largus_forum.md`). La pièce exacte n'est juste que dans 28 % des cas ; la famille l'est
dans 75 à 89 % des cas quand elle concorde avec la catégorie du forum.

**Première tentative, rejetée.** Les étiquettes de famille ont été ajoutées au classifieur de pièces (21 643 exemples).
Le modèle a reculé : démo 94 -> 77 %, refus du hors-sujet 100 -> 80 % (`results/20261124-0823-largus-famille.md`).

**Deux niveaux, retenu.** Un modèle de familles est entraîné sur L'Argus et sur l'amorçage (`ml/train_family_reranker.py`,
93 % sur la validation de L'Argus). Il reclasse les pannes du modèle en service : score = p(panne) x p(famille) ^ alpha.
Alpha a été réglé sur dev, démo et audit, puis vérifié sur le contrôle :

| Chaîne complète, top-1 | Mots-clés : en service | Mots-clés : alpha 0,25 | Hybride : en service | Hybride : alpha 0,25 |
| --- | ---: | ---: | ---: | ---: |
| Dev | 90 % | 90 % | 92 % | 92 % |
| Démo | 94 % | 94 % | 94 % | 94 % |
| Audit d'Oran | 82 % | 84 % | 82 % | 87 % |
| Contrôle (jamais vu) | 88 % | 94 % | 88 % | 94 % |
| Hors-sujet refusé | 100 % | 100 % | 100 % | 100 % |

Alpha 0,5 gagne sur dev (94 %) mais perd sur l'audit ; alpha 1 et 2 perdent sur la démo et le hors-sujet. Gains modestes
(1 à 2 cas par jeu) mais tous dans le même sens. Le fichier (`ml/artifacts/famille_rerank_a0.25.joblib`, 31 Mo) reste
hors git, parce que son vocabulaire est tiré des textes de L'Argus ; `DEMARRER-DALIL.bat` l'utilise s'il est présent.

## Sur de vrais textes de conducteurs : le jeu de test L'Argus (26/11/2026)

104 cas réels, à cause confirmée, jamais utilisés pour entraîner ni régler (`data/test/README.md`) :

| Chaîne complète | Modèle de référence seul | Deux niveaux, alpha 0,25 (en service) |
| --- | ---: | ---: |
| Mots-clés : top-1 / top-3 | 34 / 48 % | 36 / 55 % |
| Hybride : top-1 / top-3 | 28 / 47 % | **34 / 57 %** |
| « Je ne sais pas » à tort (hybride) | 27 % | **9 %** |
| Temps moyen (hybride, sans cache) | 8,8 s | (même chaîne) |

Lecture :
- **Sur de vrais textes, DALIL est bien moins bon que sur les jeux de l'équipe** (environ 55 % contre 90 % et plus pour la
  bonne pièce dans les 3 premières). C'est le biais que l'on soupçonnait : les jeux de l'équipe ont le même auteur que les
  exemples d'entraînement. Le jeu d'Oran reste la mesure de référence pour le mémoire.
- Le classifieur à deux niveaux confirme son gain sur ces textes indépendants (+10 points de top-3 en hybride, trois fois
  moins d'abstentions à tort).
- Les vrais textes sont plus longs : 8,8 s par diagnostic en hybride, proche de la limite de 10 s.
- **Tenir compte du véhicule** (fréquence des familles de pannes par modèle, tirée de L'Argus, lissée) a été simulé hors
  ligne avant d'être développé : au mieux deux cas de plus sur 104 en top-1, rien en top-3. Piste abandonnée.

### Fiches de pannes supplémentaires : essai non retenu (26/11/2026)

12 des 45 erreurs sur les vrais cas venaient de pièces qui ne sont la pièce principale d'aucune panne type. Dix fiches ont
été écrites, avec 10 exemples chacune, puis mesurées sur un **jeu de contrôle** de 43 vrais cas tiré avant toute correction :

| Chaîne complète, top-1 / top-3 | Avant | Avec les 10 fiches |
| --- | --- | --- |
| Jeu L'Argus étudié (104) | 36 / 57 % | 35 / 61 % |
| **Contrôle L'Argus (43)** | 37 / 58 % | 37 / 54 % |
| Audit d'Oran / contrôle d'Oran | 87 / 91 %, 94 / 100 % | 82 / 89 %, 88 / 100 % |

Le gain n'existe que sur le jeu qui a servi à écrire les fiches : c'est un sur-ajustement, que seul le jeu de contrôle
permettait de voir. Les fiches restent en brouillon (`data/seed/brouillons/`) ; il leur faudra de vrais exemples.

## Vrais exemples vérifiés tirés de L'Argus (26/11/2026, en service)

Les étiquettes de pièce déduites de tout un message ne sont justes que dans 28 % des cas. On ne garde donc que les
**causes affirmées** par l'auteur (`ml/extraire_causes_largus.py`) :
- « c'était bien la bobine », « panne résolue en changeant le démarreur » ;
- « j'ai changé la pompe et tout marche », avec la réussite dite dans la même phrase.

Les hypothèses (« si c'était… », « peut-être ») et les pièces homonymes (durite du turbo, sonde d'air…) sont écartées.
Les règles seules plafonnent à 60-65 % de justes (trois échantillons de 60 relus) ; chaque cause extraite a donc été
**vérifiée une à une** par Claude : 179 justes sur 250, puis 35 sur 50. Sont gardées les 194 dont la pièce est la pièce
principale d'une panne type. Les identifiants vérifiés, sans texte, sont dans `data/largus/causes_verifiees.json` ;
`python ml/extraire_causes_largus.py --verifiees` reconstruit les exemples, puis
`python ml/train_baseline.py --exemples-reels data/processed/largus_causes_verifiees.jsonl --out <base>.joblib` et
`python ml/train_family_reranker.py --base <base>.joblib --alphas 0.25`.

| Chaîne complète hybride, top-1 / top-3 | Avant (deux niveaux) | + 160 exemples | + 194 exemples (en service) |
| --- | --- | --- | --- |
| Dev | 92 / 98 % | 96 / 98 % | 96 / 98 % |
| Démo | 94 / 100 % | 94 / 100 % | 94 / 100 % |
| Audit d'Oran | 87 / 91 % | 89 / 91 % | 89 / 91 % |
| Contrôle d'Oran | 94 / 100 % | 94 / 100 % | 94 / 100 % |
| L'Argus, jeu étudié | 35 / 59 % | 40 / 60 % | 40 / 60 % |
| **L'Argus, contrôle jamais vu** | 40 / 56 % (abst. 9 %) | 47 / 58 % (12 %) | **49 / 63 % (7 %)** |

Alpha du second niveau revérifié sur les jeux de réglage avec ce nouveau modèle de base (0,15 / 0,25 / 0,5) : 0,25 reste
le meilleur. Les mêmes 160 cas versés comme « cas semblables » dans la recherche ont été essayés : neutres (contrôle
top-1 42 -> 40 %, abstention 16 -> 9 %), non retenus. Le fichier du modèle reste local, hors git.

**Bilan de L'Argus** : le classifieur à deux niveaux (familles), ces 194 vrais exemples et les deux jeux de test réalistes
sont ce qui a servi ; les étiquettes de pièce brutes, le véhicule, les fiches sans vrais exemples et les cas semblables
n'ont rien apporté ou ont fait reculer le modèle. Sur le contrôle jamais vu, la bonne pièce en tête passe de 37 % (avant
toute utilisation de L'Argus dans le modèle, mots-clés) à 49 % (hybride).

## Temps de réponse sur les textes longs (26/11/2026)

Profil d'un diagnostic hybride sur les 6 vrais textes les plus longs (840 à 900 caractères) : vecteur de la question
1,3 à 4,6 s, reclassement 2,7 à 6,1 s, garde-fou et classifieur négligeables ; jusqu'à 10,5 s au total.

| Réglage (jeu L'Argus de réglage, hybride) | top-1 / top-3 | moyen | 95e centile |
| --- | --- | ---: | ---: |
| Actuel (texte entier, 10 passages) | 40 / 60 % | 5,8 s | 8,2 s |
| Recherche sur les 400 premiers caractères | 40 / 58 % | 4,5 s | 5,8 s |
| 400 caractères + 6 passages reclassés | 38 / 58 % | 3,8 s | 4,1 s |
| 600 caractères | 39 / 59 % | 6,7 s | 6,7 s |
| 400 caractères + modèle des vecteurs en int8 | 14 / 20 % | 4,4 s | 5,7 s |

- **Le modèle des vecteurs en int8 est à proscrire** : ses vecteurs ne correspondent plus à ceux de la base (calculés en
  float16 sur Kaggle), le garde-fou prend tout pour du hors-sujet (abstention 46 à 84 %).
- Raccourcir le texte fait gagner sur les cas lents mais coûte 1 à 2 cas sur 104 ; les temps varient d'une mesure à
  l'autre sur ce portable. **Réglage inchangé** (`retrieval_query_chars = 0`), sous la limite des 10 s en moyenne et au
  95e centile. Pour un ordinateur plus lent : `DALIL_RETRIEVAL_QUERY_CHARS=400` (`backend/app/config.py`).


## Techniconnexion et CamemBERT (27/11/2026, V2 mise en service)

**Données** : forum Techniconnexion (30 421 discussions, accord des administrateurs déclaré par l'utilisateur, écrit à
archiver ; fiche `data/sources/techniconnexion.md`). Nettoyage maximal du bruit : citations (`blockquote`) et formules
du forum retirées, pseudonymes et coordonnées masqués, sujets qui ne sont pas des pannes (tutoriels, achats, listes)
et questions de procédure écartés. Étiquette de famille gardée seulement si deux indices concordent : la rubrique du
forum (« +domaine ») **et** une pièce nommée dans la question (« +accord ») ; sur 120 étiquettes relues, 73 à 82 % de
justes avec l'accord, 31 à 44 % sans. 19 006 exemples exportés, 1 529 discussions reliées à une panne type. Vrais
exemples vérifiés un à un : 153 de plus (192 causes relues, 39 mises de côté comme **contrôle Techniconnexion jamais
vu**, `data/test_prive/techniconnexion_controle.jsonl`), en plus des 196 de L'Argus.

**CamemBERT** (Kaggle, jeu privé `dalil-camembert`, données nettoyées seulement) : CamemBERT-familles (17 602 exemples
des deux forums, validation 91,7 % contre ~90,5 % pour le TF-IDF, 0,02 à 0,09 s par texte) et CamemBERT-pièces
(916 exemples, dev 83 %). Voir `ml/kaggle/README.md`.

| Chaîne complète hybride, top-1 / top-3 | En service | V2 : + vrais ex. des 2 forums, familles des 2 forums | V4n : idem, 349 ex., familles sans procédures | CamemBERT-familles (a 0,25) |
| --- | --- | --- | --- | --- |
| Dev | 96 / 98 % | 96 / 98 % | 96 / 98 % | 96 / 98 % |
| Démo | 94 / 100 % | 94 / 100 % | 94 / 100 % | 94 / 100 % |
| Audit d'Oran | 89 / 91 % | 89 / 91 % | 89 / 91 % | **87** / 91 % |
| Contrôle d'Oran | 94 / 100 % | 94 / 100 % | 94 / 100 % | **88** / 100 % |
| L'Argus, jeu de réglage | 40 / 60 % | 43 / 64 % | 43 / 64 % | 43 / 61 % |
| **L'Argus, contrôle jamais vu** (43) | **49** / 63 % | 42 / 65 % | 44 / 65 % | 44 / 70 % |
| **Techniconnexion, contrôle jamais vu** (39) | 33 / 59 % | **46 / 67 %** | 44 / 67 % | 44 / 64 % |

Alpha réglé sur les jeux de réglage seulement (0,15 / 0,25 / 0,5 : 0,25 reste le meilleur pour chaque variante).
Résultats complets : `ml/results/20261127-*`.

**Décision : rien n'est mis en service.** Toutes les variantes gagnent 11 à 13 points sur le contrôle Techniconnexion
et 3 à 4 sur le jeu de réglage L'Argus, mais perdent 2 à 3 cas sur 43 sur le contrôle L'Argus, et CamemBERT-familles
recule sur l'audit et le contrôle d'Oran. La règle (mieux sur les deux contrôles, sans recul ailleurs) n'est pas
remplie. Sur les 82 cas des deux contrôles réunis, V2 fait mieux que le modèle en service (36 contre 34 en top-1, 54
contre 50 en top-3) : c'est à l'équipe de trancher si ce gain global justifie le recul sur L'Argus. **Mise à jour du 27/11/2026 : V2 mise en service** sur décision de l'utilisateur (top-3 meilleur sur les deux contrôles,
Oran inchangé), à remesurer sur le jeu de test d'Oran ; ancien modèle gardé (`famille_rerank_a0.25_avant-v2-20261126.joblib`). CamemBERT
n'apporte rien de plus que le TF-IDF ici, pour 443 Mo et un temps de réponse plus long.

Modèle **tout CamemBERT** (CamemBERT-pièces + CamemBERT-familles, alpha 0,25) : nettement moins bon (dev 84 / 94 %,
démo 82 / 100 %, audit 84 / 91 %, contrôle d'Oran 94 / 94 %, contrôle L'Argus 33 / 56 %, contrôle Techniconnexion
46 / 67 %) : 916 exemples par pièce ne suffisent pas à un encodeur, alors que le TF-IDF s'en contente.

## Remesure du 03/12/2026 : modèle en service, avant et après les 6 fiches des voyants

Réglages du lanceur (recherche hybride avec reclassement, classifieur à deux niveaux V2, sans modèle de langage), sur
des copies isolées de la base, des vecteurs et du cache d'index. « Avant » : référentiels du 28/11 ; « après » :
6 fiches de plus (capteur ABS, airbag, pression des pneus, capteur de pression des pneus, capteur d'angle de volant,
FAP colmaté). Résultats : `ml/results/20261203-1551-remesure-avant.*` et `20261203-1610-remesure-apres.*`.

| Chaîne complète hybride, top-1 / top-3 | Avant | Après |
| --- | --- | --- |
| Dev | 96 / 98 % | 96 / 98 % |
| Démo | 94 / 100 % | 94 / 100 % |
| Audit d'Oran | 89 / 91 % | **91 / 93 %** |
| Contrôle d'Oran | 94 / 100 % | 94 / 100 % |
| L'Argus, jeu de réglage | 43 / 64 % | 43 / 64 % |
| L'Argus, contrôle jamais vu (43) | 42 / 65 % | **44** / **63** % |
| Techniconnexion, contrôle jamais vu (39) | 46 / 67 % | 46 / 67 % |

« Avant » retrouve au point près les chiffres de V2 du 27/11 : les mesures d'`evaluate.py` n'ont jamais été touchées
par le défaut de chargement du reclassement au démarrage. Les 6 fiches ne font pas reculer le diagnostic comme les
10 fiches du 26/11 : un cas gagné sur l'audit d'Oran (« ri7a ta3 l'essence », qui n'était pas reconnu), un cas gagné
en top-1 et un perdu en top-3 sur le contrôle L'Argus (pompe à carburant, ctl035), rien d'autre ne bouge. Fiches
gardées : elles sont nécessaires aux voyants ABS, airbag, pneus, ESP et FAP.

## Professeur et élève : nouveau modèle français (25/12/2026, en service)

**Pourquoi.** Le classifieur en service a appris de 892 cas vérifiés à la main ; 31 des 81 pièces n'en ont aucun. Les deux
forums contiennent pourtant 83 204 discussions utilisables, où la cause est souvent écrite plus loin que la question : dans
le retour de l'auteur. Lire tout cela à la main est impossible ; un grand modèle ouvert le fait.

**Méthode.**
1. `ml/preparer_discussions.py` : discussions entières et anonymisées, rangées par utilité (cas vérifiés, auteur qui annonce
   une solution, auteur qui revient, réponses seules). Les 363 cas des jeux privés sont exclus et 546 discussions sont mises
   de côté pour un contrôle final, jamais entraînées. Compléments : `ml/preparer_mqa.py` (3 083 discussions de L'Argus
   absentes de notre base) et `ml/preparer_anglais.py` (16 427 cas anglais citant une pièce de la liste, pièces rares d'abord).
2. Le **professeur** (`ml/kaggle/professeur.py`, carnets 07) lit chaque discussion et rend : la preuve recopiée, l'état
   (confirmée, probable, inconnue, hors sujet), la pièce prise dans la liste, les autres pièces à vérifier, et les symptômes
   résumés comme un conducteur les dirait, sans nommer la cause.
3. `ml/preparer_eleve.py` : jeu d'entraînement (question d'origine et résumé, réponse souple, poids selon la confiance).
4. L'**élève** (`ml/kaggle/eleve.py`, carnet 08) : CamemBERT v2 (après lecture libre des forums) et CamemBERTa v2, exportés
   pour l'application (ONNX), comparés seuls et mélangés au classifieur actuel par `ml/evaluer_eleve.py`.

**Mesure du professeur** (`ml/evaluer_professeur.py`), sur 300 cas vérifiés à la main qu'il ne connaît pas :

| Professeur | Pannes dites confirmées | Bonne pièce parmi elles | Vitesse (2 T4) |
| --- | ---: | ---: | ---: |
| Gemma 4 26B-A4B, 4 bits, première consigne | 282 sur 300 | 90,4 % | 0,77 discussion/s |
| Gemma 4 26B-A4B, 4 bits, consigne précisée (en production) | 283 sur 300 | 92,6 % | 0,57 (résumé des symptômes en plus) |
| Qwen4-35B-A3B, 4 bits | non mesuré, essai arrêté | - | 0,20 discussion/s |
| Qwen3.8-27B complet, TPU, sans réflexion (second juge) | 285 sur 300 | 92,6 % | 4,5 discussions/s |
| Qwen3.8-27B complet, TPU, réflexion courte | 277 sur 300 | 93,9 % | 2,0 discussions/s |

Quand Gemma (première consigne) et Qwen sans réflexion s'accordent (258 cas sur 300), la pièce est la bonne dans 95,7 % des cas :
le second juge relit toutes les discussions (`07_professeur_tpu`), et `fusionner` (`ml/preparer_eleve.py`) donne plus de poids
aux réponses communes.

Les écarts relus viennent pour partie du corrigé, écrit avant l'ajout de pièces comme la durite de carburant, et pour partie
du rangement (joint d'injecteur, poulie d'alternateur, faux contact sur un capteur) : la consigne a été précisée ensuite.

**Point de départ à battre** (`ml/evaluer_eleve.py`, classifieur seul, sans recherche ni règles) : 359 vrais cas jamais
appris, bonne pièce en premier 40,9 % (intervalle à 95 % : 36 à 46), dans les trois premières 65,2 %.

**Lecture et apprentissage.** 60 031 discussions lues, 14 595 pannes confirmées ; jeu de l'élève : 81 325 textes, 949 pour
la validation. Classifieur seul, bonne pièce en premier / dans les trois premières :

| Classifieur seul | 359 vrais cas | 51 cas neufs |
| --- | ---: | ---: |
| Ancien modèle | 41 / 65 % | 25 / 43 % |
| CamemBERT v2 (`v2`) | 45 / 77 % | 43 / 73 % |
| CamemBERTa v2 (`av2`) | 44 / 79 % | 43 / 69 % |
| `v2` sans les pannes seulement « probables » | 39 / 68 % | 39 / 71 % |
| `v2`, pièces rares renforcées | 43 / 76 % | 49 / 75 % |
| **Mélange retenu** (ancien 0,15, `v2` 0,425, `av2` 0,425) | **49 / 80 %** | **43 / 73 %** |

Les pannes « probables » aident : lire le reste des discussions est utile. Les modèles compressés (int8) perdent trop
(42 -> 35 %) et ne sont pas utilisés : 446 Mo par élève.

**Le mélange** (`ml/artifacts/melange_v5.joblib`, `BlendedClassifier`) : moyenne géométrique au niveau de la panne. Les élèves
ont appris de longs messages de forum et sont moins bons sur les phrases brèves : jusqu'à 8 mots, l'ancien modèle décide
seul ; sa part descend ensuite jusqu'à 0,15 à 30 mots. Parts et seuils choisis sur la validation et les phrases écrites par
l'équipe ; les deux contrôles de vrais cas n'ont servi qu'à constater.

**Chaîne complète, recherche hybride (celle du lanceur), 79 pannes, sans modèle de langage :**

| Jeu | Ancien, 1re / 3 premières | Nouveau, 1re / 3 premières | Écart (intervalle à 95 %) |
| --- | ---: | ---: | --- |
| 359 vrais cas de forums | 37,9 / 61,0 % | **45,1 / 75,8 %** | +7,2 [1,9 ; 12,5] / +14,8 [10,0 ; 19,5] |
| 51 cas neufs | 21,6 / 47,1 % | **37,3 / 68,6 %** | +15,7 [3,9 ; 27,5] / +21,6 [7,8 ; 35,3] |
| 54 cas écrits par l'équipe (nombre) | 50 / 53 | 50 / 53 | aucun |
| 50 phrases de réglage (nombre) | 46 / 47 | 46 / 47 | aucun |
| 45 phrases de l'audit d'Oran (nombre) | 41 / 42 | 41 / 42 | aucun |

Refus des textes hors sujet inchangés (18 sur 18) ; vrais cas sans réponse : 16 -> 4. En recherche par mots-clés seule :
36,2 / 59,1 % -> 45,7 / 75,5 % et 25,5 / 47,1 % -> 43,1 / 68,6 %. Coût : 1,3 Go de mémoire, 4 s de chargement, 0,3 à 0,6 s par
question (diagnostic complet sur le portable : 4,7 à 6,1 s sur 8 longs messages, contre 3,8 à 5,0 s). **Limites :** français seulement (la darija reste à l'ancien modèle et à ses règles) ; une vraie panne de forum sur
quatre n'est pas dans les trois premières réponses ; 51 cas neufs font une marge large ; le chiffre du mémoire reste à venir
d'Oran.

**Retour en arrière :** `OLD_MODEL=1` dans `DEMARRER-DALIL.bat` (l'ancien est aussi repris si un fichier manque).

**Pièces absentes de la liste (25/12/2026, soir).** Sur 59 421 pannes trouvées par le professeur (carnets a, b, c), 14 939
(25 %, et 32 % des confirmées) venaient d'une pièce que DALIL ne connaissait pas : aucun modèle ne pouvait les trouver, et les
jeux de contrôle, limités aux pièces de la liste, ne le montraient pas. 24 pièces et leurs pannes ajoutées (neiman, ventilateur
d'habitacle, commodo, serrures, lève-vitre, contacteur de frein, servofrein, durites d'air...) : 105 pièces, 103 pannes. Les
réponses « autre » déjà lues sont rattachées par leur nom (`NOUVELLES`, `ml/preparer_eleve.py`) : il en reste 11 %. Nouveau
contrôle `neuves` : 23 discussions mises de côté, relues à la main (`data/test_prive/controle_pieces_neuves.jsonl`, hors git).

En attendant la version 6, les pièces ajoutées ne sont reconnues que si le message les nomme. Un long message cite souvent une
pièce en passant : le poids des pièces nommées y descend à un quart (`SIGN_LONG`), réglé sur 400 questions de validation (top-3 :
232 -> 242). Les pannes inconnues de l'ancien modèle ne sont plus étouffées par lui dans le mélange. Recherche par mots-clés :

| Jeu | Version 5, avant | Avec les 24 pièces |
| --- | ---: | ---: |
| 359 vrais cas (anciennes pièces) | 45,7 / 75,5 % | 46,8 / 73,8 % (écart dans la marge) |
| 51 cas neufs (anciennes pièces) | 43,1 / 68,6 % | 43,1 / 68,6 % |
| 23 cas des pièces ajoutées | 0 / 0 (impossible) | 2 / 7 cas |
| 149 phrases courtes, du premier coup | 137 | 137 |

Recherche hybride (celle du lanceur) : cas neufs 19 -> 23 sur 51 en premier, 35 -> 36 dans les trois ; pièces ajoutées 2 et 9 sur 23 ;
phrases courtes et refus inchangés. Les 359 vrais cas n'ont pas été remesurés dans ce mode.

**Version 6, en service dans le lanceur (26/12/2026).** Les 27 743 dernières discussions lues avec la liste élargie
(`07_professeur_d` et `e` ; 102 714 en tout) ; jeu de l'élève : 176 001 textes, dont 49 765 courts (titres, premier symptôme du
résumé, poids 0,35), 1 041 de validation. Quatre élèves appris (`08_eleve`, 3 h 47) : `v2`, `v2_net` (sans fautes simulées), `av2`,
`av2_b` (autre graine) ; seuls ou par deux, ils se valent, et quatre ne font pas mieux que deux. Retenu : `v6_v2` et `v6_av2`
(0,475 chacun), ancien modèle à 0,05 dans les longs textes (choisi sur la validation) et toujours seul jusqu'à 8 mots. Poids de la
recherche et `SIGN_LONG` essayés de nouveau : aucun écart net, inchangés. Chaîne complète, première / trois premières :

| Jeu | Version 5 | Version 6 | Écart (intervalle à 95 %) |
| --- | ---: | ---: | --- |
| Validation, toutes pièces, hybride (233 tirés au hasard) | 29,6 / 56,7 % | **39,1 / 64,4 %** | +9,4 [3,4 ; 15,5] / +7,7 [2,6 ; 13,3] |
| Validation, toutes pièces, mots-clés (471) | 35,2 / 60,3 % | **44,2 / 68,6 %** | +8,9 [4,9 ; 13,0] / +8,3 [4,9 ; 11,7] |
| dont pièces ajoutées (122, nombre) | 1 / 44 | **58 / 79** | |
| dont anciennes pièces (349, nombre) | 165 / 240 | 150 / 244 | -4,3 [-8,0 ; -0,6] / +1,1 [-2,3 ; 4,3] |
| 23 cas des pièces ajoutées, mots-clés (nombre) | 2 / 7 | **12 / 18** | |
| 51 cas neufs, mots-clés (nombre) | 22 / 35 | 24 / 38 | dans la marge |
| Vrais cas sans pièce ajoutée, hybride (185 sur 359) | 47,0 / 77,8 % | 45,9 / 73,5 % | -1,1 [-5,4 ; 3,8] / -4,3 [-8,6 ; 0,0] |
| Les mêmes, mots-clés (359) | 46,8 / 73,8 % | 42,3 / 71,0 % | -4,5 [-8,4 ; -0,8] / -2,8 [-5,8 ; 0,3] |
| 149 phrases courtes, mots-clés (nombre) | 137 / 141 | 137 / 141 | aucun |

La validation est étiquetée par le professeur (juste dans neuf cas confirmés sur dix) et elle a servi au choix de la part ; elle a
la vraie proportion de pièces ajoutées (une panne sur quatre). Les 359 cas n'en contiennent aucune : la version 6, qui choisit
entre 24 pièces de plus, y perd en première place (perte nette en mots-clés, dans la marge en hybride), peu dans les trois. Refus des textes hors sujet inchangés (18 sur 18). Alerte « ne roulez pas » quand la vraie
cause est grave : 119 -> 128 sur 160. La mesure hybride a été arrêtée à mi-parcours (ordre tiré au hasard, 14 s par cas).

**Version 7, mesurée et non retenue (28 et 29/12/2026).** Le second juge (Qwen, `07_professeur_tpu`) a relu 97 865 discussions en 7 h 45, dont
toutes les françaises. Sur les 843 cas vérifiés à la main lus par les deux : bonne pièce dans 90,9 % des cas, contre 88,1 % pour
Gemma ; 93,7 % sur les 781 où ils donnent la même. Sur tout le corpus : même pièce 50 547, pièces différentes 17 779, un seul
trouve 16 275. Avec la liste de 105 pièces, Qwen ne range plus que 4,6 % des pannes dans « autre », très dispersées : la liste
suffit. Défaut corrigé dans la fusion : les lectures `a`, `b`, `c` n'avaient pas les 24 pièces ajoutées, leur « autre » ou leur
pièce voisine ne compte plus contre un juge qui les avait (réponses partagées : 40 170 -> 22 313). Autre constat : 21 % des
questions de validation dépassent les 256 jetons lus par les élèves ; `--longueur 512` est essayé.
Premier passage (`v2`, 704 questions de validation) : 512 jetons 46,0 % en premier et 71,2 % dans les trois premières, 256 jetons
45,9 et 69,6 %. `av2` à 512 jetons débordait des 15 Go de la carte : les lots de textes longs sont maintenant calculés en portions
(`portions`), le lot le plus long passe en premier, et le carnet finit en erreur si un essai s'arrête.
Mélange provisoire (ancien modèle 0,05 + `v7_v2` + `v6_av2`) contre la version 6 : 416 questions de validation où les deux juges
sont d'accord et que la version 6 n'a pas apprises, +0,2 point en premier et +1,2 dans les trois ; 359 vrais cas, +1,9 et -0,3.
Tous ces écarts sont dans la marge du hasard : rien n'est remplacé avant les deux `av2`.

**Résultat final de la version 7 (29/12/2026) : non retenue.** 24 mélanges comparés : aucun écart net. Chaîne complète, recherche par
mots-clés, ancien modèle 0,05 + `v7_v2` + `v7_av2` contre la version 6 (intervalle à 95 %) :

| Jeu | En premier | Dans les trois premières |
| --- | --- | --- |
| Validation, deux juges d'accord, jamais apprise (416) | 194 -> 201 (+1,7 [-1,0 ; +4,3]) | 294 -> 301 (+1,7 [-1,0 ; +4,3]) |
| Vrais cas vérifiés (359) | 152 -> 152 (0 [-3,3 ; +3,3]) | 255 -> 247 (-2,2 [-5,0 ; +0,6]) |
| Cas neufs (51) | 24 -> 23 | 38 -> 35 |
| Pièces ajoutées (23) | 12 -> 11 | 18 -> 19 |

`av2_freq` (fréquences réelles des pièces) ne fait pas mieux que `av2`. Plus de textes, de meilleures étiquettes et des messages entiers
ne rapportent plus rien de net avec cette taille de modèle. Classifieur de la version 6, bonne pièce dans les 1 / 3 / 5 / 10 premières :
49 / 72 / 81 / 90 % (validation) et 45 / 78 / 87 / 94 % (vrais cas) : la marge est dans le classement final, donc dans les questions de
précision. Modèles : `ml/kaggle/_outputs/08_eleve_v7` (hors git).

**Version 6b, en service dans le lanceur (01/01/2027) : mêmes modèles, autre réglage des phrases courtes.** La version 6 laissait
l'ancien modèle décider seul jusqu'à 8 mots (`--court 1.0,8,30`), un choix fait sur des phrases écrites pour les tests, proches de
celles qu'il avait apprises. Sur de vrais titres de discussions (6 mots en moyenne, jamais appris), c'était une erreur. Part ramenée
à 0,4 ; 0,2 à 0,4 se valent, 0,4 est celle qui perd le moins sur les phrases écrites. Darija et arabe : part de 1,0 gardée
(`--court-darija`, `short_dialect`). Chaîne complète, version 6 -> 6b (écart en points, intervalle à 95 %) :

| Jeu | En premier | Dans les trois premières |
| --- | --- | --- |
| Titres, recherche en service (193 tirés au hasard) | 26,9 -> **36,8 %** [+4,7 ; +15,0] | 39,9 -> **58,0 %** [+12,4 ; +23,8] |
| dont `controle` (75) | 26,7 -> 34,7 % [+1,3 ; +16,0] | 36,0 -> 56,0 % [+10,7 ; +29,4] |
| Titres, mots-clés, validation (353, a servi au choix) | 25,5 -> 39,7 % | 40,8 -> 58,6 % |
| Titres, mots-clés, `controle` (215) | 21,9 -> 34,0 % [+7,0 ; +17,2] | 37,7 -> 60,0 % [+16,3 ; +28,4] |
| Débuts de message de 25 mots, recherche en service (45) | 18 -> 19 | 27 -> 28 |
| Phrases écrites pour les tests, recherche en service (102) | 96 -> 94 | 100 -> 99 |
| Phrases d'Oran, dont darija, mots-clés (45) | 41 -> 41 | 42 -> 42 |

Alertes « ne roulez pas » sur les 193 titres : 32 -> 34. Textes hors sujet refusés, recherche en service : inchangé (18 sur 20 ; le
robinet de cuisine est refusé depuis). **En recherche par mots-clés seule, 14 sur 20 au lieu de 19** : garder la recherche hybride.
Longueur du texte, classifieur seul, mêmes 573 pannes : titre 33 / 63 % (avec une part voisine, 0,3), puis, avec la version 6, 25 mots 45 / 70 %, message entier 53 / 76 %. D'où le champ
« Ajoutez un détail » sous un résultat obtenu avec moins de 12 mots.

## Questions de précision apprises (29/12/2026 ; mesurées le 01/01/2027, non mises en service)

`ml/preparer_questions.py` (discussions à cause sûre, coupées avant la solution) -> `kaggle_run.py dataset-questions` -> carnet
`09_questions_tpu` (`ml/kaggle/questions_tpu.py` : le second juge relève les réponses que le conducteur donne lui-même) ->
`ml/apprendre_questions.py` (fréquence de chaque réponse pour chaque pièce, question la plus utile, reclassement). La mesure se fait
sur `val` et `controle`, jamais appris ; un client présent répondrait plus souvent que l'auteur d'une discussion : c'est un minimum.

**Résultat : pas de gain sûr.** Lecture des 41 381 discussions en 2 h 19, 3 réponses illisibles. Un conducteur a déjà donné 2,9 réponses
en moyenne dans son premier message, et 0,26 seulement dans la suite. Trois questions posées après un titre (classifieur, 573 pannes),
bonne pièce en premier : validation 34,5 -> 33,3 à 34,7 %, `controle` 31,5 -> 32,9 à 34,3 %. Si le client savait toujours répondre :
validation 34,5 -> 34,5 %, `controle` 31,5 -> 37,5 %. Le gain n'apparaît que sur un des deux jeux : les 14 questions écrites à la main
restent, et la table apprise (`ml/artifacts/questions.json`, hors git) n'est pas utilisée par l'application.

### Plus loin : modèles plus gros, modèles multilingues, épreuve du grand modèle (01 et 02/01/2027)

Deux questions avant de dépenser plus de calcul :

1. **Un élève plus gros, ou multilingue, fait-il mieux ?** Carnet `08_eleve_grands` (mêmes textes que la version 7) : `multilingual-e5-base`
   et `-large`, `mmBERT-base` (ils lisent aussi l'arabe) et `camembert-large`. `--grand 4` : portions plus petites pour tenir sur la carte.
   Les poids sont gardés (`hf/`) si l'export ONNX échoue.
2. **Les erreurs viennent-elles du modèle ou du message trop vague ?** `ml/preparer_expert.py` -> `kaggle_run.py dataset-expert` -> carnet
   `10_expert_tpu` -> `ml/evaluer_expert.py` : Qwen3.8-27B répond à 779 questions jamais apprises, avec la question seule, puis avec
   10 cas résolus semblables, puis avec le classement de DALIL, avec et sans réflexion. Sert aussi à juger sa darija (300 phrases).

Repère extérieur : Scania, 452 071 textes d'ateliers en 38 langues, 1 357 classes, 61 % en premier (arXiv 2210.06918).
Essais locaux sans gain sûr : connaître le modèle et le carburant de la voiture ; chercher les cas résolus semblables par mots.

**Réponse 1 : en français, grossir ne sert à rien.** Validation, 704 questions, bonne pièce en premier / dans les trois premières :

| Modèle | Paramètres | Questions | Résumés |
|---|---|---|---|
| CamemBERTv2 (version 7) | 112 M | 46,0 / 71,2 | 34,4 / 63,5 |
| multilingual-e5-base | 278 M | 44,9 / 69,7 | 35,6 / 62,5 |
| mmBERT-base | 307 M | 43,6 / 69,5 | 34,0 / 62,8 |
| CamemBERT-large | 337 M | 46,7 / 70,2 | 33,9 / 63,5 |
| multilingual-e5-large | 560 M | 44,9 / 71,0 | 33,7 / 61,8 |
| les huit modèles ensemble | | 47,0 / 72,6 | 35,6 / 63,2 |

**Réponse 2 : la limite est dans le message, pas dans le modèle.** Gemma 4 (26 milliards de paramètres, carnet `10_expert_gpu`, la file TPU étant
bloquée), question seule : validation 48,5 / 71,5, `controle` 53,1 / 76,0 ; DALIL sur les mêmes questions : 52,4 / 75,4 et 53,1 / 75,7. Avec
10 cas résolus semblables : 48,7 / 74,3 et 51,7 / 73,6. En corrigeant le classement de DALIL : 52,4 / 76,0 et 56,5 / 76,4. Un mélange des deux
gagnerait 1 à 3 points, pour un modèle de 15 Go : pas retenu.

**La marge est en arabe et en darija.** Sur 22 phrases écrites à la main, texte arabe brut, `multilingual-e5-base` trouve la pièce en premier 13
fois sans avoir rien appris en arabe, CamemBERTv2 4 fois. Suite : `ml/preparer_darija.py` (24 000 phrases d'apprentissage et 570 de contrôle) ->
`kaggle_run.py dataset-darija` -> carnets `11_darija_a` et `_b` (Gemma les réécrit en darija, lettres arabes et latines, et en arabe standard) ->
`ml/preparer_eleve_darija.py` -> `kaggle_run.py dataset-eleve-darija` -> carnet `08_eleve_darija`.
