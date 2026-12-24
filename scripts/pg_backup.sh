#!/usr/bin/env bash
# Daily logical backup of the MyPhotoX PostgreSQL database.
# Reads credentials from /opt/myphotox/db.env (chmod 600) on the production VM;
# never hard-code passwords in this script or commit .env/db.env to Git.
set -euo pipefail
umask 077

DB_ENV="${DB_ENV:-/opt/myphotox/db.env}"
BACKUP_DIR="${BACKUP_DIR:-/opt/myphotox/backups}"
HOST="${PGHOST:-127.0.0.1}"
PORT="${PGPORT:-5432}"
USER="${POSTGRES_USER:-myphotoxadmin}"
DB="${POSTGRES_DB:-myphotox}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-14}"

if [ -z "${PGPASSWORD:-}" ] && [ -f "$DB_ENV" ]; then
  set -a
  # shellcheck disable=SC1090
  . "$DB_ENV"
  set +a
fi
PGPASSWORD="${PGPASSWORD:-${POSTGRES_PASSWORD:-}}"
: "${PGPASSWORD:?Set PGPASSWORD or POSTGRES_PASSWORD in $DB_ENV}"

export PGPASSWORD
export PGSSLMODE="${PGSSLMODE:-disable}"

mkdir -p "$BACKUP_DIR"
TS="$(date -u +%Y%m%d-%H%M%S)"
FILE="$BACKUP_DIR/myphotox-$TS.dump"

pg_dump --host="$HOST" --port="$PORT" --username="$USER" --dbname="$DB" \
  --format=custom --no-owner --no-privileges --file="$FILE"

ls -lh "$FILE"
find "$BACKUP_DIR" -maxdepth 1 -name 'myphotox-*.dump' -mtime +"$RETENTION_DAYS" -delete
