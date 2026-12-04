#!/bin/sh
# Sauvegarde quotidienne de DALIL (base + photos), rejouable. À lancer depuis deploy/ par le planificateur :
#   0 3 * * * cd /srv/dalil/deploy && ./sauvegarde.sh >> sauvegardes/journal.txt 2>&1
# Garde 14 jours ; copier aussi le dossier sauvegardes/ ailleurs (autre machine), sinon une panne du disque emporte tout.
#
# Chiffrement (docs/securite.md) : chaque fichier est chiffré (AES-256, gpg) avec DALIL_BACKUP_PASSPHRASE (fichier
# .env), une phrase longue gardée AUSSI hors du serveur : sans elle, une sauvegarde volée ne sert à rien ; sans elle
# non plus, on ne restaure rien. Sans phrase, le script refuse, sauf avec --en-clair (essai sur le portable).
#
# Restauration : ./verifier-sauvegarde.sh la rejoue dans une base jetable (à faire chaque mois) ; pour de vrai :
#   gpg --batch --passphrase "$DALIL_BACKUP_PASSPHRASE" -d base-AAAAMMJJ.sql.gz.gpg | gunzip \
#     | docker compose -f docker-compose.prod.yml exec -T db psql -U dalil dalil
set -eu
cd "$(dirname "$0")"
[ -f .env ] && . ./.env
mkdir -p sauvegardes
chmod 700 sauvegardes
umask 077
jour=$(date +%Y%m%d-%H%M)

chiffrer() {   # entrée standard -> fichier $1 (chiffré si une phrase est donnée)
  if [ -n "${DALIL_BACKUP_PASSPHRASE:-}" ]; then
    gpg --batch --yes --symmetric --cipher-algo AES256 --passphrase-fd 3 -o "$1.gpg" 3<<EOF
$DALIL_BACKUP_PASSPHRASE
EOF
  else
    cat > "$1"
  fi
}

if [ -z "${DALIL_BACKUP_PASSPHRASE:-}" ] && [ "${1:-}" != "--en-clair" ]; then
  echo "$(date) : DALIL_BACKUP_PASSPHRASE absente : sauvegarde refusée (ou relancer avec --en-clair)" >&2
  exit 1
fi

docker compose -f docker-compose.prod.yml exec -T db pg_dump -U dalil --no-owner dalil | gzip | chiffrer "sauvegardes/base-$jour.sql.gz"
docker compose -f docker-compose.prod.yml exec -T api tar -C /app/uploads -czf - . | chiffrer "sauvegardes/photos-$jour.tar.gz"
find sauvegardes -name "*.gz*" -mtime +14 -delete
echo "$(date) : sauvegarde $jour faite"
