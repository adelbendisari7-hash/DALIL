# DALIL : diagrammes de cas d'utilisation (UML)

Les diagrammes montrent ce que chaque acteur fait avec DALIL. Ils correspondent aux écrans et aux routes de l'API qui existent dans le code. Images en PNG (pour Word) et en SVG (vectoriel, sans perte au zoom) dans `images/`.

**Notation.** Bonhomme : acteur. Ellipse : cas d'utilisation. Cadre : limite du système. Flèche à triangle blanc : généralisation (l'acteur du bas hérite des cas de l'acteur du haut). Flèche pointillée « include » : le cas de base comprend toujours l'autre. Flèche pointillée « extend » : le cas se greffe sur le cas de base, au besoin. Les acteurs de droite sont des acteurs secondaires.

## Acteurs

| Acteur | Rôle dans le code | Hérite de |
| --- | --- | --- |
| Visiteur | sans compte | |
| Client inscrit | `driver` | Visiteur |
| Mécanicien | `mechanic` | Client inscrit |
| Employé de magasin | membre d'un magasin (`shop_members`), accès réglés par le gérant | |
| Gérant de magasin | `shop_owner`, propriétaire de la fiche (`shops.owner_user_id`) | Employé de magasin |
| Administrateur | `admin`, double authentification obligatoire en production | |

## 1. Vue globale

![Cas d'utilisation : vue globale](images/uc-1-vue-globale.png)

## 2. Automobiliste : diagnostic et recherche de pièce

![Cas d'utilisation : diagnostic et recherche de pièce](images/uc-2-automobiliste-diagnostic.png)

Le diagnostic comprend toujours le choix du véhicule ; la dictée, le bruit du moteur, le code OBD, les voyants et les précisions (questions, détail ajouté) s'y ajoutent au besoin. Le résultat mène aux magasins qui ont la pièce.

## 3. Client inscrit : voitures et services du compte

![Cas d'utilisation : compte client](images/uc-3-client-compte.png)

## 4. Espace magasin : gérant et employés

![Cas d'utilisation : espace magasin](images/uc-4-magasin.png)

L'employé n'a que les accès donnés par le gérant (demandes, prix, produits, suppression, statistiques, fiche). Seul le gérant gère l'équipe ; l'administration de DALIL n'a aucun écran pour cela.

## 5. Mécanicien

![Cas d'utilisation : mécanicien](images/uc-5-mecanicien.png)

Le mécanicien note le prénom du client, jamais son numéro. Les magasins qui reçoivent sa demande voient le nom de son garage. Une fois son garage vérifié par l'équipe, il donne aussi son avis sur les diagnostics que les automobilistes de sa wilaya lui envoient (sans leur nom ni leur numéro).

## 6. Administrateur

![Cas d'utilisation : administrateur](images/uc-6-administrateur.png)

## Description textuelle d'un cas principal : « Obtenir un diagnostic »

| Rubrique | Contenu |
| --- | --- |
| Acteur principal | Automobiliste (visiteur ou client) |
| Précondition | Aucune (pas de compte nécessaire) |
| Scénario nominal | 1. L'automobiliste choisit son véhicule (marque, modèle, année, motorisation). 2. Il décrit la panne par écrit, à la voix ou en faisant écouter le bruit du moteur ; il peut ajouter un code OBD et les voyants allumés. 3. DALIL analyse la description et affiche jusqu'à trois causes, chacune avec la pièce concernée et un niveau de confiance. 4. L'automobiliste choisit une pièce et voit les magasins classés. |
| Variante 3a | Deux causes sont trop proches : DALIL pose une à trois questions fermées (« Je ne sais pas » est une réponse possible), puis affine le résultat. |
| Variante 3a bis | La description fait moins de 12 mots : DALIL propose d'ajouter un détail et refait le diagnostic avec le texte complété. |
| Variante 3b | La confiance est trop basse ou la demande est hors sujet : DALIL répond qu'il ne sait pas et conseille un mécanicien. |
| Variante 3c | La panne touche la sécurité (freins, direction, carburant, surchauffe) : « ne roulez pas » s'affiche en premier. |
| Postcondition | Le diagnostic est enregistré avec la version du modèle et les passages utilisés. |
