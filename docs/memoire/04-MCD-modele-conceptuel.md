# DALIL : modèle conceptuel des données (MCD, Merise)

Le MCD décrit les données du métier, indépendamment de la base choisie. Il est découpé en trois vues ; une entité grisée avec « … » est détaillée dans une autre vue.

**Notation Merise.**
- Rectangle : **entité**, avec son identifiant souligné et ses propriétés.
- Ellipse : **association**, avec ses propriétés éventuelles sous le trait (ex. « répondre » porte « disponible » et « prix »).
- Cardinalités `min,max` écrites du côté de l'entité : combien de fois une occurrence de l'entité participe à l'association. Ex. `1,1` côté PRODUIT et `0,n` côté MAGASIN pour « proposer » : un produit est proposé par un seul magasin, un magasin propose zéro ou plusieurs produits.

## 1. Cœur : diagnostic, pièces, véhicules, magasins

![MCD : cœur du système](images/mcd-1-coeur-diagnostic-pieces-magasins.png)

Lecture du parcours : un UTILISATEUR lance un DIAGNOSTIC ; une DEMANDE DE PIÈCE peut en être issue et porte sur une FAMILLE DE PIÈCE ; les MAGASINS y répondent (disponible, prix). Les familles sont reliées aux PANNES TYPES et aux CODES OBD par des poids, aux RÉFÉRENCES exactes (qui conviennent à une VERSION de véhicule) et aux PRODUITS des magasins.

## 2. Compte client : voitures, carnet, papiers, pleins, sons, revente, dossiers des mécaniciens

![MCD : compte client et voitures](images/mcd-2-compte-client-voitures.png)

La cardinalité `0,2` de « avoir pour empreinte » vient de la règle du code : une empreinte par état du moteur (ralenti, accéléré). Pour la lisibilité, les liens vers VERSION depuis DIAGNOSTIC, DEMANDE et DOSSIER MÉCANICIEN ne sont pas dessinés ; ils figurent dans le MLD.

## 3. Magasin : gérance, équipe, revendication, avis, catalogue, pièces mises de côté

![MCD : magasin](images/mcd-3-magasin-equipe-catalogue.png)

« noter » relie un UTILISATEUR et un MAGASIN une seule fois (un avis par compte et par magasin, modifiable).

## Règles de gestion principales

| N° | Règle |
| --- | --- |
| RG1 | Une commune appartient à une seule wilaya ; une wilaya compte au moins une commune. |
| RG2 | Un matricule de voiture est unique dans toute la base. |
| RG3 | Une référence de pièce désigne une seule famille et convient à une seule version de véhicule ; elle est lue dans une table, jamais produite par un modèle. |
| RG4 | Un produit appartient à un seul magasin et à une seule famille ; il peut convenir à plusieurs versions. |
| RG5 | Une demande de pièce porte sur une seule famille ; plusieurs magasins peuvent y répondre, chacun une fois. |
| RG6 | Un magasin a au plus un gérant ; il peut avoir plusieurs employés, dont le gérant règle les accès. |
| RG7 | Un client donne au plus un avis par magasin ; l'avis est « vérifié » s'il a vraiment eu affaire au magasin. |
| RG8 | Une pièce mise de côté concerne un client et un magasin ; le magasin voit le prénom et un code de retrait, jamais le numéro. |
| RG9 | Un mécanicien suit des dossiers de voitures de clients avec le prénom du client seulement. |
| RG9 bis | Un diagnostic fait l'objet d'au plus un deuxième avis ; l'auteur de la demande est celui qui a lancé le diagnostic (un compte est exigé). Un avis est donné par un seul mécanicien, le premier qui répond, jamais par l'auteur lui-même ; il ne voit ni le nom ni le numéro du client. Un client attend au plus trois avis à la fois. |
| RG10 | Tout passage de la base de connaissances porte une licence. |

## Boucles (cycles) du modèle

**Dans la base, aucune dépendance circulaire.** Le graphe des 84 clés étrangères a été contrôlé : aucune boucle entre tables. Les tables se créent donc dans un ordre simple (celui du script du MPD), sans contrainte ajoutée après coup. La seule référence à soi-même est la hiérarchie des familles de pièces (`part_categories.parent_id`). Elle peut être vide, ce qui permet les familles de premier niveau.

**Dans le MCD, quelques boucles d'associations existent, et aucune n'est redondante.** Pour chacune, on a vérifié qu'aucune association ne se déduit des autres :

| Boucle | Pourquoi les deux chemins sont nécessaires |
| --- | --- |
| UTILISATEUR → lancer → DIAGNOSTIC → être issue de → DEMANDE → émettre → UTILISATEUR | Une demande peut exister sans diagnostic (recherche directe), et un diagnostic peut être fait sans compte |
| UTILISATEUR → posséder → VOITURE → concerner → DIAGNOSTIC → lancer → UTILISATEUR | Un diagnostic ne porte pas toujours sur une voiture enregistrée |
| MAGASIN → proposer → PRODUIT → être de la famille → FAMILLE → vendre la famille → MAGASIN | « Vendre la famille » est déclaré ou observé, même sans catalogue en ligne |
| MAGASIN → répondre → DEMANDE → porter sur → FAMILLE → être de la famille → PRODUIT → proposer → MAGASIN | Un magasin peut répondre « disponible » pour une pièce absente de son catalogue |
| UTILISATEUR → posséder → VOITURE → transmettre → TRANSFERT → céder → UTILISATEUR | Après la revente, la voiture change de propriétaire : seul « céder » garde le vendeur |

**Deux liens doubles, voulus et tenus cohérents par le code :**
- **OPÉRATION → concerner → VOITURE**, alors que l'opération rejoint aussi la voiture par son PASSAGE AU GARAGE. Le lien direct sert pour les opérations notées sans passage, et pour le calcul des échéances. Quand une opération a un passage, le code lui donne toujours la voiture de ce passage (`routers/account.py`).
- **DIAGNOSTIC → porter sur → DOSSIER MÉCANICIEN**, alors que le diagnostic rejoint aussi le mécanicien par « lancer ». Le code refuse qu'un diagnostic ou une demande cite le dossier d'un autre mécanicien (`owned_job`, `routers/mechanic.py`).
- **DEUXIÈME AVIS → porter sur → DIAGNOSTIC → lancer → UTILISATEUR**, et dans la base `second_opinions.user_id` mène aussi à l'utilisateur. Ce n'est pas une seconde information : c'est le même compte, recopié pour retrouver vite les demandes d'un client et les effacer avec son compte. Le code ne crée une demande que pour un diagnostic du compte connecté (`_own_session`, `routers/opinions.py`).

Le passage au MLD (règles appliquées et correspondance entité par entité) est dans `05-MLD-modele-logique.md`.
