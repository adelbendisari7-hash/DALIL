# Installer DALIL sur un nouveau PC (travail à deux)

Pour un membre de l'équipe qui rejoint le projet. Compter 20 à 30 minutes, surtout des téléchargements.

## 1. Avant de commencer

- Accepter l'invitation GitHub au dépôt `adelbendisari7-hash/DALIL` (reçue par e-mail).
- Installer :
  - **Git** : https://git-scm.com
  - **Python 3.12** : https://www.python.org (cocher « Add Python to PATH » à l'installation)
  - **Node.js 22** : https://nodejs.org
  - **VS Code** et l'extension **Claude Code** (facultatif mais conseillé)

## 2. Récupérer le projet

Dans une invite de commandes, dans le dossier où ranger le projet (pas dans OneDrive : la synchronisation gêne
Python et Node) :

```
git clone https://github.com/adelbendisari7-hash/DALIL.git
cd DALIL
```

## 3. Lancer DALIL

Double-cliquer sur `DEMARRER-DALIL.bat`. La première fois, il installe tout (plusieurs minutes), crée une base
locale avec les données de démonstration (magasins marqués [DÉMO]) et ouvre le site sur http://localhost:3000.

**Ce que vous avez :** tout DALIL, avec la recherche par **mots-clés**. C'est suffisant pour travailler sur l'interface,
les magasins, les comptes, l'entretien, les tests.

**Ce que vous n'avez pas, et c'est voulu :**

| Élément | Pourquoi il n'est pas sur GitHub | Comment l'avoir |
| --- | --- | --- |
| Modèles de la recherche hybride (`ml/artifacts/`, 2,4 Go) | Trop lourds ; le classifieur est tiré de données privées (L'Argus, Techniconnexion) | Dépôt Hugging Face privé de l'équipe : demander l'accès à Adel |
| Données des forums et jeux de test privés | Accords des éditeurs : elles restent sur le PC d'Adel | Pas nécessaires pour développer ; seulement pour réentraîner les modèles |
| La base locale d'Adel (`backend/dalil.db`) | Contient ses comptes de test | Chacun a la sienne, créée par le lanceur |
| Les secrets (`.env`, `deploy/essai/.env.essai`, `.secrets.env`) | Mots de passe | Jamais partagés par écrit ; demander de vive voix si besoin |

## 4. Travailler à deux sans conflits

Une branche par tâche, fusionnée sur GitHub après relecture :

```
git switch main
git pull                              # récupérer le travail de l'autre
git switch -c nom-de-la-tache         # nouvelle branche
...  modifier, tester  ...
git add -A
git commit -m "Ce que fait la modification"
git push -u origin nom-de-la-tache
```

Puis sur GitHub : **Pull request** → l'autre relit → **Merge**. L'intégration continue lance tous les tests sur chaque
pull request : on ne fusionne que si elle est verte.

Règles d'équipe :
- **Se répartir les tâches** pour ne pas modifier les mêmes fichiers en même temps.
- **`docs/SUIVI.md`** est commun : `git pull` juste avant d'y écrire, et ajouter ses lignes à la fin du journal.
- **Lancer les tests avant de pousser** :
  - serveur : `cd backend` puis `.venv\Scripts\python -m pytest -q`
  - site : `cd frontend` puis `npx playwright test`
- **Jamais de secret, de base de données ni de donnée privée dans git** (`.gitignore` les écarte déjà).

## 5. Claude Code

Claude Code lit `CLAUDE.md` (les règles du projet) et `docs/SUIVI.md` (où on en est) au début de chaque session :
il reprend là où l'équipe s'est arrêtée. Ses souvenirs personnels, eux, restent sur chaque PC.

## En cas de problème

- « Python est introuvable » : réinstaller Python en cochant « Add Python to PATH ».
- Le site affiche des erreurs pendant 15 secondes au démarrage : normal, l'API démarre (le lanceur l'attend).
- Pour vérifier l'API : http://localhost:8000/health (`ready: true` quand les modèles sont chargés).
