# Sécurité de DALIL

> Mise en place le 04/12/2026. Chaque protection a un test dans `backend/tests/test_securite.py` (37 tests) ; l'intégration continue (`.github/workflows/ci.yml`, tâche `securite`) contrôle aussi les dépendances, le code et les secrets à chaque envoi sur GitHub.
> **Tout ce qui reste à faire est dans la liste « Reste à faire (ne pas oublier) »**, juste après les contrôles.
> Aucun site n'est invulnérable : le but est de rendre chaque attaque difficile, de la voir vite et d'en limiter les dégâts. Les points marqués **À faire** ne se règlent pas dans le code. Ils dépendent du serveur, du domaine ou de l'équipe.

## Contrôles à lancer

| Quoi | Commande |
| --- | --- |
| Tests de sécurité | `cd backend && .venv/Scripts/python -m pytest -q tests/test_securite.py` |
| Failles connues des dépendances | `cd backend && .venv/Scripts/python -m pip_audit -r requirements.txt` ; `cd frontend && npm audit --omit=dev` ; idem dans `mobile/` |
| Analyse du code Python | `cd backend && .venv/Scripts/python -m bandit -q -r app -ll` |
| Administrateurs | `python -m app.comptes_admin --liste` (et `--admin`, `--retirer`, `--reset-2fa`, `--deconnecter`) |
| Sauvegarde restaurable | `deploy/verifier-sauvegarde.sh` (chaque mois) |

## Reste à faire (ne pas oublier)

> Liste unique de tout ce qui n'a pas été fait le 04/12/2026, parce que cela dépend du serveur, du domaine, d'un fournisseur ou de l'équipe, ou parce que c'est une amélioration pour plus tard. Cocher ici à mesure ; `docs/SUIVI.md` y renvoie.

### Avant la mise en ligne (bloquant)

- [ ] **Serveur durci** : mises à jour automatiques (`unattended-upgrades`), pare-feu `ufw` (22, 80 et 443 seulement), SSH par clé seulement, connexion `root` interdite, `fail2ban`.
- [ ] **Administrateurs** nommés sur le serveur (`python -m app.comptes_admin --phone 05... --admin`) ; chacun active sa double authentification. Vérifier avec `--liste` qu'aucun administrateur n'a « NON ».
- [ ] **Sauvegardes** :
  - [ ] `DALIL_BACKUP_PASSPHRASE` choisie, longue, rangée **hors du serveur** (gestionnaire de mots de passe de l'équipe) ;
  - [ ] `sauvegarde.sh` programmée chaque nuit (crontab) et essayée une première fois pour de vrai ;
  - [ ] `verifier-sauvegarde.sh` essayé une première fois (les deux scripts n'ont jamais tourné sur un serveur) ;
  - [ ] copie des sauvegardes sur une autre machine, plus une copie hors ligne (rançongiciel).
- [ ] **Domaine derrière Cloudflare** (offre gratuite) pour absorber un DDoS. Régler ensuite `DALIL_PROXY_IP_HEADER=cf-connecting-ip`, sinon les limites par adresse comptent tous les clients comme un seul.
- [ ] **SPF, DKIM et DMARC** (`v=DMARC1; p=reject`) à l'achat du domaine, pour que personne n'envoie d'e-mail au nom de DALIL.
- [ ] **Dependabot** activé sur GitHub (Settings > Code security) : alertes et mises à jour des dépendances.
- [ ] **Version des modèles figée** : `DALIL_MODELS_REVISION` (identifiant de commit du dépôt Hugging Face) dans le `.env` de production.
- [ ] **Analyse dynamique** OWASP ZAP (mode « baseline ») contre une copie en ligne, puis correction de ce qu'elle trouve.
- [ ] **Test d'intrusion par une personne extérieure** à l'équipe, avant le vrai lancement.
- [ ] **Déclaration à l'ANPDP** (loi 18-07), déjà dans `docs/plan-mise-en-ligne.md` : y décrire les mesures de ce document.
- [ ] Première intégration continue sur GitHub regardée : la nouvelle tâche `securite` (pip-audit, bandit, npm audit, gitleaks) et le contrôle « conteneurs sans root » doivent être verts. Ils n'ont tourné qu'en local.

### Quand un fournisseur de SMS sera choisi

- [ ] **Vérifier le numéro à l'inscription** par un code SMS. Aujourd'hui, une inscription par mot de passe ne prouve pas le numéro. D'où trois règles qui pourront alors être assouplies : pas de rôle d'administrateur par l'inscription, pas de revendication immédiate de magasin, mot de passe oublié réglé par l'administrateur.
- [ ] **Mot de passe oublié par SMS** (code à usage unique, court), à la place du mot de passe provisoire donné par l'administrateur.
- [ ] Garder les limites (5 SMS par heure et par numéro, 5 par minute par adresse) et surveiller le coût dans la page Sécurité (`otp_flood`).

### Équipe (humain, à refaire régulièrement)

- [ ] Double authentification pour **tout** membre de l'équipe qui a un rôle d'administrateur.
- [ ] Former l'équipe à l'hameçonnage : DALIL ne demande jamais un mot de passe ni un code par téléphone ou par message ; un code SMS ne se donne à personne.
- [ ] Chaque mois : restauration d'essai (`verifier-sauvegarde.sh`), lecture de la page Admin > Sécurité, `pip-audit` et `npm audit`.
- [ ] Relecture de sécurité à chaque grosse modification (`/security-review` dans Claude Code), et un test de sécurité pour chaque nouvelle route.

### Améliorations du code pour plus tard

- [ ] **Durée de conservation du journal de sécurité** : la table `security_events` grossit sans fin. Effacer au-delà de 6 mois, par une commande quotidienne, en même temps que les rappels du jour.
- [ ] **Limiteurs partagés** : ils sont en mémoire, ce qui ne vaut que pour un seul processus de l'API. Avec plusieurs processus ou serveurs, les passer dans Redis (sinon chaque processus a ses propres compteurs).
- [ ] **CSP sans `'unsafe-inline'`** pour les scripts : un nonce par page (middleware Next.js). Cela rendrait toutes les pages dynamiques ; à mesurer.
- [ ] **Jeton hors de `localStorage`** : un cookie `HttpOnly; Secure; SameSite=Strict` empêcherait un script injecté de lire le jeton. Il faudrait alors une protection CSRF. Gros changement, à décider avec l'équipe.
- [ ] **Codes de secours de la double authentification** (10 codes à usage unique), pour ne pas dépendre de `app.comptes_admin --reset-2fa` si le téléphone est perdu.
- [ ] **Changement de `DALIL_JWT_SECRET`** : il déconnecte tout le monde et rend illisibles les secrets de double authentification, qui sont chiffrés avec cette clé. Prévoir une clé de chiffrement séparée (`DALIL_TOTP_KEY`) avant la première rotation.
- [ ] **Alertes envoyées** : aujourd'hui, il faut ouvrir la page Sécurité. Envoyer une notification ou un e-mail à l'administrateur quand une alerte apparaît (nouvel administrateur, avalanche d'échecs).
- [ ] **Application Android, version commerciale** : la publier avec `DALIL_APP_URL=https://...` seulement (la version d'essai accepte http et toute adresse), avec une clé de signature gardée hors de git.

### Outils du projet

- [ ] Graphe : les documents (`docs/`, fiches) n'ont pas été réanalysés le 04/12/2026, seul le code l'a été. Relancer `/graphify --update` avec une clé Gemini, ou dans Claude Code, pour y intégrer `docs/securite.md`.

## 1. Injections

- **SQL** : toutes les requêtes passent par l'ORM SQLAlchemy, avec des paramètres ; aucune requête n'est construite en collant du texte.
- **Commandes système** : aucune donnée d'un client n'arrive à un shell.
- **XSS** : React échappe tout ce qu'il affiche. Les deux seuls `dangerouslySetInnerHTML` affichent un QR code produit par une bibliothèque à partir d'une adresse du site. La politique CSP (section 8) bloque les scripts venus d'ailleurs.
- **Injection de prompt** : le modèle de langage ne choisit que parmi les pannes candidates. Une panne inventée est écartée. Les pièces et les références viennent toujours de la base, jamais du modèle. Son explication est coupée à 300 caractères, et les liens, adresses e-mail, numéros et balises en sont retirés (`clean_explanation`, `services/diagnosis/llm.py`).
- **Formules dans Excel** : un texte venu d'un utilisateur ou d'OpenStreetMap qui commence par `= + - @` est neutralisé avant d'être écrit dans un fichier Excel (`safe_cell`, liste de visite OSM).
- Tests : `test_explication_du_modele_*`, `test_le_modele_ne_peut_pas_inventer_une_panne`, `test_injection_de_formules_*`.

## 2. Authentification

- Mots de passe hachés avec **scrypt** et un sel par mot de passe, comparés en temps constant.
- Règles du mot de passe : 8 caractères au moins. Sont refusés les mots de passe parmi les plus essayés (liste de `schemas.py`, avec des variantes algériennes), les suites (`12345678`, `azertyuiop`) et ceux qui contiennent le numéro de téléphone.
- **Blocage par numéro** : après 10 échecs en 15 minutes, le numéro est bloqué 15 minutes, même si les essais viennent de nombreuses adresses (credential stuffing). Les essais sont aussi limités par adresse IP.
- Même message que le numéro soit inconnu ou le mot de passe faux.
- **SMS** : 5 codes par heure et par numéro au plus (fraude aux SMS surtaxés, harcèlement). Un code expire en 10 minutes et accepte 5 essais au plus.
- **Numéro prouvé** : une inscription par mot de passe ne prouve pas le numéro. Conséquences :
  - en production, une telle inscription ne donne jamais le rôle d'administrateur, même avec un numéro de `DALIL_ADMIN_PHONES` (le rôle s'obtient par code SMS ou par `app.comptes_admin`) ;
  - la revendication d'une fiche de magasin ne se fait d'office qu'avec un numéro prouvé par SMS ; sinon, l'administrateur appelle le magasin ;
  - l'inscription ne donne jamais de mot de passe à un compte déjà existant (prise de compte).
- **Double authentification** (application d'authentification : Google Authenticator, Aegis, Microsoft Authenticator…) dans « Mon compte > Sécurité » :
  - conforme à la norme RFC 6238 ;
  - secret chiffré dans la base ;
  - un code déjà utilisé est refusé ;
  - désactivation avec le mot de passe ET un code.
  
  **Obligatoire pour l'administration en production** (`DALIL_ADMIN_REQUIRE_2FA`, l'API refuse de démarrer sans ce réglage).
- Mot de passe oublié : l'administrateur donne un mot de passe provisoire après avoir vérifié le titulaire, et les appareils connectés sont déconnectés. Un téléphone d'authentification perdu se règle avec `app.comptes_admin --reset-2fa`.
- Tests : `test_mots_de_passe_faibles_*`, `test_inscription_ne_prend_pas_*`, `test_numero_administrateur_*`, `test_blocage_par_numero_*`, `test_trop_de_sms_*`, `test_double_authentification_*`, `test_code_totp_conforme_*`, `test_administration_exige_*`.

## 3. Sessions et jetons

- Jetons JWT :
  - signés HS256 ; tout autre algorithme est refusé, dont `none` ;
  - expiration et date d'émission exigées ;
  - 30 jours au plus (vérifié au démarrage en production).
- **Révocation** :
  - « Déconnexion » annule le jeton de l'appareil, même s'il a été copié avant ;
  - « Déconnecter mes autres appareils », un changement de mot de passe, une réinitialisation ou la suppression du compte rendent tous les anciens jetons inutilisables (`token_version`).
- **CSRF** : sans objet. Le jeton voyage dans l'en-tête `Authorization`, jamais dans un cookie ; un autre site ne peut donc pas agir à la place du client (CORS sans `credentials`). **Fixation de session** : sans objet (un nouveau jeton à chaque connexion).
- Le site oublie la connexion dès que l'API refuse le jeton.
- Tests : `test_jetons_falsifies_refuses`, `test_deconnexion_annule_*`, `test_compte_supprime_*`, `test_changer_son_mot_de_passe_*` (`test_mot_de_passe.py`).

## 4. Contrôle d'accès

- Chaque ressource est vérifiée côté serveur à chaque requête, avec la même réponse 404 qu'une ressource inexistante :
  - voitures, entretiens, papiers et pleins : `_own` ;
  - mises de côté et demandes de pièce : auteur ou jeton ;
  - magasins : gérant, ou employé avec la bonne permission (`shop_team.shop_for`) ;
  - administration : `require_admin` sur tout le routeur.
- **Diagnostics** : leurs numéros se suivent, et n'importe qui pouvait lire le texte d'un autre. Désormais, il faut le jeton remis à la création (gardé sur le téléphone) ou être connecté au compte qui l'a fait.
- Un client ne peut jamais se donner le rôle `admin`, ni par `PATCH /auth/me`, ni en ajoutant un champ dans le JSON (schémas Pydantic fermés).
- Tests : `test_diagnostic_d_un_autre_*`, `test_revendication_immediate_*`, `test_role_administrateur_*`, et les tests existants de chaque fonction.

## 5. Données sensibles

- **HTTPS** : Caddy en production (certificat automatique), Cloudflare pour l'essai en ligne ; HSTS sur le site, l'API et le frontal.
- Les réponses propres à un compte sont marquées `Cache-Control: no-store`. Le service worker ne garde jamais en cache une requête connectée ni `/me`, `/auth`, `/admin`, `/part-requests` ou `/diagnosis`, et l'ancien cache a été effacé (`dalil-data-v2`). La déconnexion vide ce cache.
- Sont chiffrés : le secret de double authentification dans la base, et les sauvegardes (section 11).
- Aucun secret dans git : historique contrôlé le 04/12/2026 (rien trouvé), puis gitleaks à chaque envoi. Fichiers `.env` exclus de git.
- **Loi 18-07** : collecte minimale, suppression du compte sur demande (voitures, photos, notifications, équipes). Les adresses IP sont remplacées par une empreinte, et le journal de sécurité ne contient ni adresse IP ni mot de passe.

## 6. Fichiers envoyés

- **Photos** : JPEG seulement (vérifié par le contenu), 1 Mo et 4 096 px au plus. Les métadonnées sont retirées, dont la position GPS. Le nom est tiré au hasard, et le dossier n'est pas exécutable (`services/media.py`).
- **Excel et CSV** :
  - 5 Mo au plus, lus sans jamais garder plus en mémoire ;
  - archive `.xlsx` refusée si elle dépasse 50 Mo une fois ouverte (bombe zip) ;
  - 20 000 lignes au plus ;
  - `defusedxml` installé, qu'openpyxl utilise automatiquement contre les entités XML (XXE, « milliard de rires »).
- Tests : `test_bombe_zip_*`, `test_entites_xml_neutralisees`, tests existants de `media.py`.

## 7. Requêtes vers l'extérieur

- **SSRF** : l'adresse d'abonnement aux notifications ne peut viser qu'un vrai service d'envoi (Google, Mozilla, Apple, Microsoft), en https sur le port 443. Une machine interne, `169.254.169.254` ou un faux sous-domaine sont refusés à l'abonnement et à l'envoi. Les autres appels sortants vont à des adresses fixes (Nominatim, RappelConso).
- **Redirection ouverte** : `?next=` n'accepte qu'une page de DALIL (`safeNext`, `lib/api.ts`). Une notification ne peut ouvrir qu'une page de DALIL.
- **Désérialisation** : les modèles `joblib` ne sont lus que depuis `ml/artifacts/` (fichiers de l'équipe), jamais depuis un envoi. Les modèles Hugging Face sont chargés en local seulement (`local_files_only`), et leur téléchargement se fige avec `DALIL_MODELS_REVISION`.
- Tests : `test_abonnement_aux_notifications_*`, `test_services_de_notification_reels_acceptes`.

## 8. En-têtes et configuration

- **Site** (`next.config.mjs`) :
  - politique CSP : seulement DALIL, les tuiles OpenStreetMap et l'API ; `frame-ancestors 'none'`, `object-src 'none'`, `base-uri 'self'` ;
  - `nosniff`, `X-Frame-Options DENY`, `Referrer-Policy`, `Permissions-Policy` (micro, position et appareil photo pour DALIL seulement), HSTS, `Cross-Origin-Opener-Policy` ;
  - en-tête « Next.js » retiré.
- **API** (`main.py`) : CSP `default-src 'none'`, `nosniff`, `DENY`.
- **CORS** : seulement les origines déclarées, sans cookie, méthodes et en-têtes listés.
- **Production** : `/docs`, `/redoc` et `/openapi.json` sont fermés. Une erreur imprévue ne montre au client ni trace ni version.
- **L'API refuse de démarrer en production** si l'un de ces réglages est faux : clé par défaut, code SMS fixe, SQLite, mot de passe de base de développement, double authentification des administrateurs non exigée, CORS `*`/`localhost`/`http`, jetons de plus de 30 jours, clé des notifications absente.
- Tests : `test_en_tetes_*`, `test_cors_*`, `test_erreur_imprevue_*`, `test_reglages_de_production_*`.

## 9. Disponibilité

- Limites par adresse IP :
  - toutes requêtes : 600 par minute (la surveillance `/health` n'est jamais bloquée) ;
  - diagnostic : 20 par minute ;
  - connexion : 10 par minute ;
  - SMS : 5 par minute ;
  - retours, contacts et demandes de pièce : 30 par minute.
- Le limiteur oublie les clients silencieux : sa mémoire ne grossit pas sous une avalanche d'adresses.
- Requêtes de plus de 6 Mo refusées (API et Caddy). Les listes sont bornées (`limit`), et le modèle de langage a un plafond mensuel d'appels et un délai.
- Les expressions régulières qui lisent un texte d'utilisateur portent sur des champs de longueur bornée (pas de ReDoS).
- **À faire** : le domaine derrière Cloudflare (offre gratuite) pour absorber un vrai DDoS.
- Tests : `test_requete_trop_lourde_*`, `test_limite_globale_*`, `test_limiteur_ne_grossit_pas_*`, `test_demandes_de_piece_limitees_*`.

## 10. Chaîne d'approvisionnement

- **Audit du 04/12/2026** :
  - Python : aucune faille connue (`pip-audit`) ; pip et setuptools de l'environnement mis à jour ;
  - site : `postcss` 8.4.31, livré avec Next.js 15, contenait des failles ; il est forcé en 8.5.34 (`overrides` de `package.json`) ;
  - application : aucune faille connue ;
  - `npm audit` donne 0 faille.
- Fichiers de verrouillage gardés (`package-lock.json`). Paquets connus seulement, et pas de script inconnu.
- Images Docker minces (`python:3.12-slim`, `node:22-alpine`), lancées **sans root**. En production, elles tournent en lecture seule, sans privilège supplémentaire (`cap_drop: ALL`, `no-new-privileges`) ; l'intégration continue vérifie l'utilisateur.
- **À faire** : activer Dependabot sur GitHub (Settings > Code security) pour recevoir les mises à jour.

## 11. Infrastructure

- Seul Caddy est ouvert sur Internet (80, 443). La base et l'API restent sur le réseau interne de Docker.
- **Sauvegardes** (`deploy/sauvegarde.sh`) :
  - chiffrées en AES-256 (gpg) avec `DALIL_BACKUP_PASSPHRASE` ; le script refuse de sauvegarder sans cette phrase ;
  - dossier en 700, gardées 14 jours ;
  - `deploy/verifier-sauvegarde.sh` les restaure dans une base jetable et compte les lignes.

  Les deux scripts sont écrits et leur syntaxe est vérifiée, mais ils n'ont jamais tourné contre un vrai serveur : à essayer dès la mise en ligne.
- **À faire sur le serveur** (le jour de la mise en ligne) :
  - mises à jour automatiques (`unattended-upgrades`) ;
  - pare-feu `ufw` (22, 80 et 443 seulement) ;
  - SSH par clé seulement, `root` interdit, `fail2ban` ;
  - copie des sauvegardes sur une autre machine, dont une hors ligne (rançongiciel) ;
  - phrase des sauvegardes rangée hors du serveur ;
  - restauration essayée chaque mois.

## 12. Surveillance et réponse aux incidents

- **Journal de sécurité** (table `security_events`, page **Admin > Sécurité**). Il enregistre :
  - les échecs de connexion, de SMS et de double authentification, et les numéros bloqués ;
  - les accès refusés (403) et les limites atteintes ;
  - les nouveaux administrateurs et les rôles changés ;
  - les mots de passe changés, la double authentification activée ou désactivée, les « déconnecter tous les appareils ».
  
  Une alerte rouge apparaît au-delà d'un seuil sur la dernière heure, et toujours pour un nouvel administrateur ou une double authentification désactivée. Les mêmes lignes vont aussi dans le journal du serveur (`dalil.securite`). Les actions des administrateurs restent dans `admin_actions`.
- **Plan de réponse** (qui fait quoi) :
  1. **Constater** : alerte de la page Sécurité, ou signalement d'un client. Noter l'heure et ce qu'on voit.
  2. **Couper** :
     - compte suspect : `python -m app.comptes_admin --phone ... --deconnecter`, puis `--retirer` s'il s'agit d'un administrateur ;
     - clé volée ou fuite probable : changer `DALIL_JWT_SECRET` et redémarrer. Tous les comptes sont alors déconnectés, et les doubles authentifications sont à refaire (leur secret dépend de cette clé).
  3. **Comprendre** : lire `security_events` et `admin_actions` autour de l'heure. Garder une copie du journal avant toute correction.
  4. **Réparer** : corriger, ajouter un test qui reproduit l'attaque, déployer. Restaurer une sauvegarde si des données ont été modifiées.
  5. **Prévenir** : avertir les comptes touchés en clair (ce qui s'est passé, ce qu'ils doivent faire). En cas de fuite de données personnelles, prévenir l'autorité de protection des données (loi 18-07) sans tarder.
  6. **Écrire** un compte rendu daté dans `docs/` : cause, durée, correction, ce qui change.

## 13. Facteur humain et logique métier

- Faux magasins : une fiche créée en libre-service attend la vérification par appel de l'administrateur. Une revendication sans numéro prouvé attend aussi.
- Abus : retours, contacts, demandes et mises de côté limités. Un retour « pièce trouvée » compte une fois par client et par jour. Les mises de côté expirent.
- Les magasins ne voient jamais le numéro du client pour une mise de côté (prénom et code de retrait seulement).
- **À faire** :
  - 2FA obligatoire pour tout membre de l'équipe ;
  - former l'équipe au hameçonnage : DALIL ne demande jamais un mot de passe ni un code par téléphone ou par message, et un code SMS ne se donne à personne ;
  - à l'achat du domaine, enregistrements **SPF, DKIM et DMARC** (`v=DMARC1; p=reject`), pour que personne n'envoie d'e-mail au nom de DALIL.

## 14. Application mobile et PWA

- Le service worker ne garde rien de personnel (section 5), et une correction de sécurité arrive au prochain chargement (`sw.js` jamais en cache).
- L'APK ne contient aucun secret (contrôlé le 04/12/2026) : seulement l'adresse du site.
- Seule la version commerciale (`DALIL_APP_URL=https://...`) se publie : elle n'accepte que https et n'ouvre aucun autre site dans l'application. La version d'essai, qui accepte http et toute adresse pour le tunnel, ne se publie pas. L'adresse saisie au premier lancement n'accepte que `http(s)://`.

## 15. Tests et processus

- 37 tests de sécurité (`test_securite.py`), en plus des tests de chaque fonction (accès refusé à un autre compte, jetons des demandes de pièce…).
- À chaque envoi sur GitHub : `pip-audit`, `bandit`, `npm audit` (site et application), gitleaks, contrôle des conteneurs sans root et refus de démarrer avec des réglages de développement.
- **À faire avant le vrai lancement** :
  - une analyse dynamique (OWASP ZAP, mode « baseline », contre une copie en ligne) ;
  - surtout, un **test d'intrusion par une personne extérieure** à l'équipe ;
  - ensuite, une relecture de sécurité à chaque grosse modification (`/security-review` dans Claude Code).
