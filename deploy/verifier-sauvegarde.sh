#!/bin/sh
# Vérifie qu'une sauvegarde se restaure vraiment (docs/securite.md, à faire chaque mois) : la dernière sauvegarde de
# la base est rejouée dans une base PostgreSQL jetable (conteneur temporaire, effacé à la fin), puis on compte les
# comptes, les magasins et les diagnostics. Une sauvegarde jamais restaurée n'est pas une sauvegarde.
#   ./verifier-sauvegarde.sh [sauvegardes/base-AAAAMMJJ-HHMM.sql.gz.gpg]
set -eu
cd "$(dirname "$0")"
[ -f .env ] && . ./.env
fichier=${1:-$(ls -t sauvegardes/base-*.sql.gz* 2>/dev/null | head -n 1)}
[ -n "$fichier" ] || { echo "Aucune sauvegarde dans sauvegardes/"; exit 1; }
nom=dalil-verif-$$
image=$(docker build -q ../db)   # même image que la base de production (PostGIS + pgvector)
docker run -d --rm --name "$nom" -e POSTGRES_PASSWORD=verif -e POSTGRES_DB=dalil -e POSTGRES_USER=dalil \
  "$image" >/dev/null
trap 'docker stop "$nom" >/dev/null 2>&1 || true' EXIT
until docker exec "$nom" pg_isready -U dalil -d dalil >/dev/null 2>&1; do sleep 1; done
docker exec "$nom" psql -q -U dalil dalil -c "CREATE EXTENSION IF NOT EXISTS postgis; CREATE EXTENSION IF NOT EXISTS vector;" \
  >/dev/null 2>&1 || true
case "$fichier" in
  *.gpg) gpg --batch --passphrase "${DALIL_BACKUP_PASSPHRASE:?phrase de chiffrement absente}" -d "$fichier" ;;
  *) cat "$fichier" ;;
esac | gunzip | docker exec -i "$nom" psql -q -U dalil dalil >/dev/null
for table in users shops diagnosis_sessions products; do
  n=$(docker exec "$nom" psql -tA -U dalil dalil -c "SELECT count(*) FROM $table" 2>/dev/null || echo "ABSENTE")
  echo "$table : $n"
done
echo "$(date) : restauration de $fichier vérifiée"
