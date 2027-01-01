# DALIL : cahier des charges allégé et bilan de réalisation

*État au 5 décembre 2026. Version courte du cahier des charges complet (`docs/cahier-des-charges.md`) ; le suivi détaillé est dans `docs/SUIVI.md`.*

## 1. Le projet

**DALIL** répond à une question : « ma voiture a ce problème, quelle pièce me faut-il et quel magasin la vend près de chez moi ? ».

- **Cadre** : projet de fin d'études en binôme, inscrit dans le dispositif « un diplôme, une startup » (arrêté 1275). Soutenance prévue en mai ou juin 2027.
- **Zone** : Oran au lancement ; le modèle couvre déjà les 69 wilayas (découpage de 2026).
- **Supports** : site web conçu pour le téléphone, installable (PWA), et application Android (Capacitor).

## 2. Problème et solution

**Problème.** En Algérie, on trouve une pièce détachée par téléphone et de boutique en boutique. Les magasins sont spécialisés par marque ou par famille de pièces, mais cette information n'est écrite nulle part.

**Solution : trois briques reliées.**

1. **Diagnostic assisté par IA** : l'automobiliste décrit la panne (texte, voix, bruit du moteur, code OBD, voyants) ; DALIL propose jusqu'à trois causes classées, chacune avec la pièce concernée et un niveau de confiance.
2. **Annuaire qualifié des magasins** : chaque magasin est décrit par les marques et les familles de pièces qu'il vend, puis par son catalogue réel.
3. **Recommandation** : pour une pièce et un véhicule, DALIL classe les magasins selon leur probabilité d'avoir la pièce, leur distance et leur fiabilité, et explique ce classement.

## 3. Acteurs

| Acteur | Ce qu'il fait dans DALIL |
| --- | --- |
| Visiteur (automobiliste sans compte) | Diagnostic, recherche de pièce, magasins classés, contact, « en panne sur la route » |
| Client inscrit | En plus : ses voitures et leur carnet, demandes de pièces, pièces mises de côté, avis, prix suivis, notifications |
| Mécanicien | En plus : les voitures de ses clients (prénom seulement), leur historique, la fiche de son garage |
| Gérant de magasin | Inscription ou revendication de la fiche, catalogue, équipe et accès, statistiques, réponses aux avis |
| Employé de magasin | Selon les accès donnés par le gérant : demandes, prix, produits, pièces mises de côté |
| Administrateur | Validation des magasins, imports (CSV, OpenStreetMap), modération, indicateurs, journaux de sécurité |

## 4. Ce qui a été réalisé

### 4.1 Diagnostic

- Description par **texte**, **dictée**, **bruit du moteur** (15 secondes enregistrées, reconnues par un modèle de sons), **code OBD-II** (codes expliqués en français) et **voyants** du tableau de bord.
- **Questions de précision** quand deux causes sont trop proches ; le client peut répondre « Je ne sais pas ». Sous un seuil de confiance, c'est DALIL qui dit ne pas savoir.
- **Détail à ajouter** : après une description de moins de 12 mots, le client complète sur place, et le diagnostic est refait.
- **Règles de sûreté** : freinage, direction, roue ou pneu, surchauffe, pression d'huile affichent « ne roulez pas » en premier ; un feu ou une fuite de carburant a sa propre consigne (sortir, s'éloigner, Protection civile) ; chaque résultat rappelle qu'il s'agit d'une aide.
- **Darija** (lettres latines et arabes) et **fautes courantes** reconnues par un lexique avant toute la chaîne.
- **Hors sujet** (téléphone, réfrigérateur, moto, politesse) : aucune pièce de voiture n'est proposée.
- **Codes OBD** : 127 codes génériques expliqués en français ; un code propre au constructeur est signalé comme tel, sans sens inventé.
- **Écouter le résultat** à voix haute (voix du téléphone, français ou arabe).
- **Deuxième avis d'un mécanicien** : le client (avec un compte) envoie son diagnostic aux mécaniciens de sa wilaya, sans son nom ni son numéro ; seuls répondent ceux dont le garage est vérifié par l'équipe, et le premier qui répond confirme la cause ou en nomme une autre. Chaque réponse devient un vrai exemple candidat pour l'entraînement, à relire.
- **Trois niveaux de réponse** pour la pièce : famille de pièce (toujours), référence trouvée dans une table, référence confirmée par un magasin vérifié. Une référence n'est jamais produite par un modèle.

### 4.2 Pièces et magasins

- Taxonomie des pièces (16 familles, 105 sous-familles, synonymes) et recherche directe par nom ou par référence.
- **Liste et carte des magasins** sans choisir de pièce, du plus près au plus loin ou par wilaya.
- **Score des magasins** (cinq signaux : produit compatible au catalogue, marque, famille de pièce, proximité, fiabilité), avec un poids léger pour les avis à partir de 3 avis vérifiés. La raison du classement est affichée.
- **Comparaison des prix**, carte et liste, tri « du plus près », lien « Itinéraire », contact par **appel** ou **WhatsApp** (message prérempli avec véhicule et pièce).
- Retour **« pièce trouvée ? »** qui modifie le score (compté une fois par client et par jour, seulement si ce client a d'abord contacté le magasin).

### 4.3 Compte client

- **Voitures** (matricule unique dans toute la base, signalement d'un matricule déjà pris).
- **Carnet d'entretien** (passages au garage, opérations, échéances indicatives), **papiers** (contrôle technique, assurance, rappels avant la date de fin), **pleins** et consommation réelle (alerte de hausse anormale), **bilan des dépenses**.
- **Son du moteur** : empreinte de la voiture en bon état, puis contrôle d'un nouvel enregistrement ; aucun enregistrement n'est gardé.
- **Rappels des constructeurs** (RappelConso) pour le modèle de la voiture.
- **Demande de pièce diffusée** aux magasins qui vendent la marque et la famille (photo facultative) ; **pièce mise de côté** avec un code de retrait (le magasin voit le prénom, jamais le numéro).
- **Prix suivis**, **notes et avis** sur les magasins (avis « vérifié » après un vrai contact), **notifications** sur le téléphone.
- **Carnet transmis à l'acheteur** lors d'une revente ; **carnet en PDF** (complet, ou sans prix pour un acheteur) ; suppression du compte (mot de passe demandé ; une fiche de magasin qui portait le numéro personnel n'est plus affichée).
- **Rappels de saison** (vents de sable, chaleurs, premières pluies, froid), une fois par an.
- **Vérifier une voiture d'occasion** avant d'acheter (sans compte) : points à regarder sur place, entretiens qui ont dû être faits au kilométrage annoncé, rappels du constructeur ; verdict « grave », « à négocier » ou « rien d'inquiétant ».
- Page **« En panne sur la route »** : consignes de sécurité, garages et dépanneurs proches, position à partager.

### 4.4 Espace magasin

- **Inscription guidée** en moins de 3 minutes : adresse placée sur la carte, horaires structurés (« ouvert maintenant »), marques et familles ; détection des doublons et des fiches à revendiquer ; vérification par un appel de l'administrateur.
- **Catalogue** : saisie rapide, import Excel (modèle téléchargeable), photo du produit, confirmation des prix ; historique des prix.
- **Équipe** : le gérant ajoute des employés et règle leurs accès ; journal du magasin.
- **Demandes** et **pièces mises de côté** à traiter, **statistiques** (apparitions, vues, contacts, pièces cherchées à proximité), récapitulatif de la semaine, badge « Répond vite », réponse aux avis.
- **Garages** avec leurs spécialités, proposés après un diagnostic ; **dépanneurs** pour la page « En panne ».

### 4.5 Mécanicien et administration

- **Mécanicien** : dossiers des voitures de ses clients, diagnostics et demandes de pièces rattachés à chaque voiture, relance en un clic, fiche du garage ; **avis demandés** par les automobilistes de sa wilaya, une fois son garage vérifié (ouverts à toutes les wilayas après 24 h).
- **Administration** : validation ou rejet des magasins, revendications, fusion des doublons (tout ce qui est rattaché à la fiche supprimée est repris), import CSV et OpenStreetMap (62 lieux d'Oran importés en brouillons), saisie terrain, import des références de pièces, modération des avis, signalements de matricules, indicateurs, journal des actions et journal de sécurité.

### 4.6 Sécurité et données personnelles

Mots de passe chiffrés (scrypt), double authentification obligatoire pour l'administration en production, jetons révocables dans un cookie protégé (HttpOnly, CSRF), en-têtes et politique de contenu (CSP), limites de débit, blocage par numéro, journal de sécurité, photos nettoyées de leur position GPS, adresses IP jamais gardées en clair. Collecte minimale, consentement, suppression du compte (loi 18-07 modifiée par la loi 25-11).

## 5. Intelligence artificielle

**Chaîne de diagnostic** : normalisation (langue, darija, lexique) → recherche hybride (mots-clés et vecteurs) dans la base de connaissances → classifieur de familles de pièces, complété par les pannes que le texte nomme lui-même → modèle de langage (facultatif) → règles de sûreté et questions de précision.

**Variantes comparées** (cahier, section 6.2), sur des jeux écrits par l'équipe :

| Variante | 20 cas de démonstration, top-1 | Temps par diagnostic |
| --- | ---: | ---: |
| A. TF-IDF + régression logistique | 94 % | 0,1 s |
| B. mmBERT affiné | 59 % | 0,2 s |
| C. Recherche + modèle de langage affiné | 82 % | 20 s |
| D. Chaîne complète + modèle de langage affiné | 88 % | 20 à 46 s |

- **En service** : un mélange de trois classifieurs. Un classifieur à deux niveaux (le modèle de référence propose, un modèle de familles appris sur de vrais cas de forums reclasse) et deux modèles français de type CamemBERT, dont le poids augmente avec la longueur du texte ; le premier décide seul sur les phrases courtes en darija ou en arabe, que les deux autres n'ont pas apprises. Ils ont été entraînés par la méthode « professeur et élève » : un grand modèle ouvert a lu 102 714 discussions de forums et donné la pièce en cause, les petits modèles ont appris à la trouver depuis la question seule. Sur 185 vrais cas vérifiés et jamais appris, la bonne pièce est en premier dans 46 % des cas et dans les trois premières dans 74 % (ancien modèle, sur les 359 cas du même jeu : 38 % et 61 %). Sur un tirage plus difficile de 233 pannes, avec leur vraie part de pièces ajoutées récemment (une sur quatre), la bonne pièce est en premier dans 39 % des cas et dans les trois premières dans 64 %.
- **Modèle de langage** : le modèle de langage affiné (Qwen3-4B + LoRA, entraîné sur Kaggle) reste une option : il ne gagne pas assez en précision pour ses 20 à 46 secondes sur le processeur d'un portable, alors que le cahier demande moins de 10 secondes.
- **Sons du moteur** : modèle général exporté en ONNX, plus une empreinte propre à chaque voiture.
- **Chiffre du mémoire** : il viendra du jeu de test d'Oran (cas réels annotés par des mécaniciens), qui ne sert jamais à entraîner.

## 6. Données

- Sources de diagnostic sous licence, chacune avec sa fiche (`data/sources/`, `data/SOURCES.md`) : NHTSA, OBDex, RappelConso, Stack Exchange, forums francophones avec accord déclaré.
- Magasins : visite de terrain, OpenStreetMap, inscription par les magasins eux-mêmes.
- Données de démonstration toujours marquées (`is_demo`, préfixe « [DÉMO] », références « FICTIF-… »).

## 7. Architecture et technologies

| Couche | Choix |
| --- | --- |
| Interface | Next.js et TypeScript, site installable (PWA), carte Leaflet sur fond OpenStreetMap, application Android Capacitor |
| API | Python, FastAPI (documentation OpenAPI automatique), environ 150 points d'entrée |
| Base de données | PostgreSQL + PostGIS (positions) + pgvector (vecteurs de recherche) ; SQLite en local et dans les tests ; SQLAlchemy et 32 migrations Alembic |
| IA | scikit-learn, Transformers, Qwen3-Embedding, reclasseur, llama.cpp pour le modèle de langage, ONNX pour les sons ; entraînements sur Kaggle |
| Déploiement | Docker Compose ; lanceur Windows ; tunnel Cloudflare pour une démonstration en ligne |

## 8. Exigences non fonctionnelles

| Exigence | État |
| --- | --- |
| Téléphone d'abord, écran de 360 px, réseau faible | Vérifié par des tests sur téléphone simulé (360 px, tactile, 3G) |
| Recherche de magasins en moins de 1 s | Visée ; à mesurer sur l'hébergement final |
| Diagnostic en moins de 10 s | Tenue sans modèle de langage (environ 0,1 s) ; pas avec lui |
| Inscription d'un magasin en moins de 3 min, produit en moins de 30 s | Parcours prévu pour ; à chronométrer sur le terrain |
| Textes de l'interface dans des fichiers de traduction | Français et arabe |
| Traçabilité de l'IA | Chaque diagnostic garde la version du modèle, les passages utilisés et le résultat |
| Qualité | 635 tests de l'API, 17 fichiers de scénarios de bout en bout, intégration continue |

## 9. Ce qui reste à faire

1. **Essais à Oran** : jeu de test de cas réels (objectif 200), inscription chronométrée de 5 à 10 magasins, parcours de 10 à 20 automobilistes, compte rendu.
2. **Visite des magasins** importés d'OpenStreetMap, puis vérification de chaque fiche.
3. **Mise en ligne** (étape 12), sur décision de l'équipe : hébergement, nom de domaine, sauvegardes, déclaration à l'ANPDP.
4. **Version commerciale de l'application** (Play Store, iPhone) et confirmation écrite des accords sur les données des forums.

## 10. Chiffres clés

| Élément | Nombre |
| --- | ---: |
| Tables de la base | 51 |
| Clés étrangères | 84 |
| Migrations | 32 |
| Tests automatiques de l'API | 647 |
| Fichiers de scénarios de bout en bout (navigateur) | 17 |
| Wilayas couvertes | 69 |
