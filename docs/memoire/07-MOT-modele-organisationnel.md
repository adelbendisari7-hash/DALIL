# DALIL : modèle organisationnel des traitements (MOT, Merise)

Le MOT dit **qui fait quoi, où et quand** : chaque opération est placée dans la colonne du poste qui l'exécute, dans l'ordre du temps (de haut en bas). Cinq processus principaux sont décrits ; les détails viennent du code.

**Nature des opérations.**
- **Conversationnelle** (bleu) : l'utilisateur et DALIL ensemble, à l'écran.
- **Automatique** (vert) : DALIL seul, sur le serveur.
- **Manuelle** (blanc) : hors de l'application (téléphone, comptoir).

Ovale jaune : événement déclencheur. Flèche : enchaînement, avec la condition éventuelle (« doute », « validé », « rejeté »).

## 1. Diagnostic et recherche de pièce

![MOT : diagnostic et recherche de pièce](images/mot-1-diagnostic-et-recherche.png)

| N° | Opération | Poste | Nature | Moment | Résultat |
| --- | --- | --- | --- | --- | --- |
| 1 | Décrire la panne (véhicule, texte, voix, bruit, code OBD, voyants) | Automobiliste | Conversationnelle | Jour J | Description envoyée |
| 2 | Analyser la description (normalisation, recherche, classifieur, sûreté) | DALIL | Automatique | Quelques secondes | 1 à 3 causes, ou questions, ou « je ne sais pas » |
| 3 | Préciser la panne (questions fermées, détail ajouté) | Automobiliste | Conversationnelle | Jour J | Résultat affiné (retour à 2) |
| 4 | Choisir la pièce | Automobiliste | Conversationnelle | Jour J | Famille de pièce choisie |
| 5 | Classer les magasins (catalogue, marque, famille, distance, fiabilité, avis) | DALIL | Automatique | Moins d'une seconde | Liste classée, avec ses raisons |
| 6 | Contacter un magasin | Automobiliste | Conversationnelle | Jour J | Contact enregistré |
| 7 | Renseigner le client | Magasin | Manuelle | Jour J | Prix, disponibilité |
| 8 | Dire si la pièce a été trouvée | Automobiliste | Conversationnelle | Plus tard | Retour enregistré |
| 9 | Mettre à jour la fiabilité du magasin | DALIL | Automatique | Aussitôt | Score modifié (une fois par client et par jour) |

## 2. Inscription et validation d'un magasin

![MOT : inscription d'un magasin](images/mot-2-inscription-magasin.png)

| N° | Opération | Poste | Nature | Moment | Résultat |
| --- | --- | --- | --- | --- | --- |
| 1 | Créer son compte (téléphone, mot de passe, wilaya, commune) | Gérant | Conversationnelle | Jour J | Compte créé |
| 2 | Inscrire le magasin, ou revendiquer une fiche existante | Gérant | Conversationnelle | Jour J (moins de 3 min) | Fiche saisie |
| 3 | Contrôler l'inscription (doublons, fiches à revendiquer) | DALIL | Automatique | Aussitôt | Fiche en attente de vérification |
| 4 | Vérifier le magasin par un appel | Administrateur | Manuelle | Après l'appel | Validé, ou rejeté avec un motif |
| 5 | Corriger la fiche (si rejet) | Gérant | Conversationnelle | Après le rejet | Fiche renvoyée (retour à 3) |
| 6 | Publier la fiche | DALIL | Automatique | Aussitôt | Fiche recommandable, action au journal |
| 7 | Remplir le catalogue, ajouter des employés | Gérant | Conversationnelle | Ensuite | Produits saisis ou importés |
| 8 | Mettre le catalogue en ligne | DALIL | Automatique | Aussitôt | Produits visibles, historique des prix |

## 3. Demande de pièce diffusée aux magasins

![MOT : demande de pièce](images/mot-3-demande-de-piece.png)

| N° | Opération | Poste | Nature | Moment | Résultat |
| --- | --- | --- | --- | --- | --- |
| 1 | Diffuser une demande (pièce, véhicule, photo facultative) | Client | Conversationnelle | Jour J | Demande créée |
| 2 | Choisir les magasins vérifiés, avec un gérant, qui vendent la famille et la marque | DALIL | Automatique | Aussitôt | Magasins prévenus sur leur téléphone |
| 3 | Répondre (disponible ou non, prix) | Magasin | Conversationnelle | Dès lecture | Réponse saisie |
| 4 | Enregistrer la réponse | DALIL | Automatique | Aussitôt | Marque et famille « observées » pour ce magasin ; client prévenu |
| 5 | Lire les réponses, contacter ou faire mettre la pièce de côté | Client | Conversationnelle | Ensuite | Contact ou mise de côté |

## 4. Pièce mise de côté

![MOT : pièce mise de côté](images/mot-4-piece-mise-de-cote.png)

| N° | Opération | Poste | Nature | Moment | Résultat |
| --- | --- | --- | --- | --- | --- |
| 1 | Demander de mettre la pièce de côté (1 à 48 h ; 3 demandes en cours au plus) | Client | Conversationnelle | Jour J | Demande créée |
| 2 | Créer la mise de côté (code de retrait à 4 chiffres) | DALIL | Automatique | Aussitôt | Magasin prévenu (prénom seul) |
| 3 | Confirmer ou refuser | Magasin | Conversationnelle | Dès lecture | Réponse saisie |
| 4 | Prévenir le client | DALIL | Automatique | Aussitôt | Notification |
| 5 | Retirer la pièce en donnant le code | Client | Manuelle | Avant l'heure limite | Pièce retirée |
| 6 | Noter « retirée » ou « pas venu » | Magasin | Conversationnelle | Au retrait | État final |
| 7 | Clore la mise de côté (expirée d'office après l'heure) | DALIL | Automatique | Heure limite | Mise de côté close |

## 5. Deuxième avis d'un mécanicien

![MOT : deuxième avis d'un mécanicien](images/mot-5-deuxieme-avis.png)

| N° | Opération | Poste | Nature | Moment | Résultat |
| --- | --- | --- | --- | --- | --- |
| 1 | Demander l'avis d'un mécanicien sur un diagnostic (question facultative ; 3 demandes en attente au plus) | Client | Conversationnelle | Jour J | Demande créée |
| 2 | Adresser la demande aux mécaniciens de la wilaya du client dont le garage est vérifié, sans son nom ni son numéro | DALIL | Automatique | Aussitôt | Mécaniciens prévenus ; toutes les wilayas après 24 h sans réponse |
| 3 | Lire le cas et répondre (confirmer, autre cause ou pièce, ou « il faut voir la voiture ») | Mécanicien (garage vérifié) | Conversationnelle | Dès lecture | Réponse saisie |
| 4 | Enregistrer l'avis (le premier qui répond l'emporte) | DALIL | Automatique | Aussitôt | Client prévenu |
| 5 | Lire l'avis, et le garage du mécanicien s'il est vérifié | Client | Conversationnelle | Ensuite | Avis lu |
| 6 | Proposer l'avis comme exemple d'entraînement (`python -m app.export_retours`) | DALIL | Automatique | À l'export | Exemple candidat, relu par l'équipe avant usage |
