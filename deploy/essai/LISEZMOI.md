# Hébergement d'essai : site sur Vercel, API sur Hugging Face, base sur Supabase

Mis en place le 01/12/2026. **Données de démonstration fictives seulement** : tout est hébergé hors d'Algérie ;
ouvrir à de vrais utilisateurs demande l'autorisation de l'ANPDP (loi 18-07, art. 44 ; `docs/plan-mise-en-ligne.md`).

| Élément | Où | Détail |
| --- | --- | --- |
| Base | Supabase, projet `dalil` (Paris) | PostgreSQL + PostGIS + pgvector ; photos rangées dans la base |
| API | Space Hugging Face `adelbendisari/dalil-api` (Docker, public : même code que GitHub) | 2 cœurs, 16 Go ; s'endort après 48 h sans visite |
| Modèles | Dépôt Hugging Face **privé** `adelbendisari/dalil-modeles` | Téléchargés au démarrage du Space (le classifieur ne doit jamais être public) |
| Site | Vercel, dossier `frontend/` | Relaie l'API ; joint l'adresse du client et une clé partagée |

## Une fois (à faire par vous)

1. **Mot de passe de la base** : Supabase > projet `dalil` > Project Settings > Database > « Reset database
   password ». Puis bouton « Connect » > « Session pooler » : recopier l'adresse dans `deploy/essai/.env.essai`
   (modèle : `env.essai.exemple`), en remplaçant `[YOUR-PASSWORD]` et `postgresql://` par `postgresql+psycopg2://`.
2. **Hugging Face** : créer un jeton en écriture (huggingface.co > Settings > Access Tokens), puis dans une invite de
   commandes : `backend\.venv\Scripts\hf auth login`.

## Ensuite (Claude ou vous)

3. `backend\.venv\Scripts\python deploy\essai\copier_connaissances.py` : tables et base de connaissances dans Supabase.
4. `backend\.venv\Scripts\python deploy\essai\preparer_space.py` : modèles (dépôt privé), secrets, puis le Space.
   La construction prend 10 à 20 minutes ; l'adresse de santé est `https://adelbendisari-dalil-api.hf.space/health`.
5. **Vercel** : importer le dépôt GitHub `adelbendisari7-hash/DALIL`, dossier racine `frontend`, avec deux variables :
   - `DALIL_API_INTERNAL` = `https://adelbendisari-dalil-api.hf.space`
   - `DALIL_PROXY_SECRET` = la valeur de `deploy/essai/.secrets.env`

## Sécurité de la base Supabase (fait le 01/12/2026)

Supabase publie par défaut les tables du schéma `public` sur son API web (clé publique). DALIL n'utilise pas cette
API : son serveur se connecte directement. Tout a donc été fermé aux rôles publics `anon` et `authenticated`
(protection par ligne sur chaque table, aucun droit, y compris pour les tables des futures migrations). Restent
signalés par Supabase, sans donnée de DALIL : la table de référence `spatial_ref_sys` et des fonctions de PostGIS.
**Après chaque nouvelle migration**, relancer le contrôle de sécurité de Supabase (Advisors).

Un mot de passe contenant `@ : / # ?` est accepté : les scripts l'encodent eux-mêmes.

## Pour la démonstration

Compte fictif : numéro 0550 00 01 01, mot de passe `demo-soutenance` (remis à zéro à chaque démarrage du Space).
