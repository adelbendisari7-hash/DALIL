# DALIL : application Android (et iPhone plus tard)

Le site DALIL emballé dans une vraie application avec [Capacitor](https://capacitorjs.com) 9. L'application ouvre
le site DALIL hébergé sur le serveur : tout le diagnostic, les magasins et les comptes restent sur le serveur, et
une mise à jour du site arrive dans l'application sans republier.

## Deux versions

| Version | Construction | L'application ouvre | Usage |
| --- | --- | --- | --- |
| Essai | `npm run apk` -> `DALIL-essai.apk` | l'adresse demandée au premier lancement, gardée ensuite | essais avec `DALIL-EN-LIGNE.bat` (adresse qui change) |
| Commerciale | `DALIL_APP_URL=https://adresse-fixe npm run apk` -> `DALIL.apk` | toujours l'adresse fixe du serveur | une fois DALIL hébergé |

Dans la version d'essai, l'écran « DALIL ne répond pas » propose « Changer l'adresse » (nouveau lancement du tunnel).

## Essayer sur un téléphone Android

1. Sur le PC : lancer `DALIL-EN-LIGNE.bat` et noter l'adresse `https://….trycloudflare.com`.
2. Copier `mobile/DALIL-essai.apk` sur le téléphone (câble USB, WhatsApp, Google Drive), puis l'ouvrir.
3. Android demande d'autoriser l'installation d'applications inconnues pour l'application qui ouvre le fichier :
   accepter, puis « Installer » (si Play Protect avertit : « Installer quand même »).
4. Ouvrir DALIL, coller l'adresse, « Ouvrir DALIL ». La position, le micro et l'appareil photo sont demandés la
   première fois qu'une page en a besoin.

Android 8 ou plus récent.

## Outils (une fois par PC, sans droits d'administrateur)

- Java 21 (Microsoft OpenJDK) et SDK Android en ligne de commande dans `%USERPROFILE%\Android` (`jdk-21…`, `Sdk`).
  Le script les trouve seul ; sinon, définir `JAVA_HOME` et `ANDROID_HOME`.
- SDK : `sdkmanager "platform-tools" "platforms;android-37.0"` (licences : `sdkmanager --licenses`). Gradle
  télécharge le reste au premier `npm run apk` (3 minutes la première fois).
- `npm install` dans `mobile/`.

## Fichiers

- `capacitor.config.ts` : identifiant `dz.dalil.app` (**définitif après la première publication**), adresse.
- `www/` : écrans locaux (adresse de DALIL, « DALIL ne répond pas »), en français et en arabe.
- `android/` : projet Android ; autorisations dans `app/src/main/AndroidManifest.xml` (position, micro, appareil
  photo) ; icônes et écran de démarrage : `node scripts/icones-android.mjs` (depuis le logo du site).
- Le site reconnaît l'application à `DALIL-App` dans l'identifiant du navigateur (pas d'encart « Installer »).

## Reste à faire avant le Play Store

1. Adresse fixe du serveur (voir `docs/plan-mise-en-ligne.md`), puis construire la version commerciale.
2. Clé de signature de l'application (à garder hors git et sauvegardée : la perdre empêche toute mise à jour) et
   construction d'un `.aab` (format demandé par le Play Store).
3. **Notifications** : le Web Push du site ne marche pas dans une application. Il faudra Firebase Cloud Messaging
   (gratuit) côté application et côté serveur (`backend/app/services/push.py`).
4. Compte Google Play Console (25 $) au nom de la société, fiche du store (captures, description, politique de
   confidentialité), test fermé, puis publication.
5. iPhone : `npx cap add ios`, sur un Mac ou un service de compilation en ligne, compte Apple (99 $ par an).
