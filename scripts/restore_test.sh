#!/usr/bin/env bash
# Verified restore test for the local PostgreSQL container: restores the latest
# custom-format pg_dump into a temporary database and compares row counts.
set -euo pipefail
umask 077

DB_ENV="${DB_ENV:-/opt/myphotox/db.env}"
BACKUP_DIR="${BACKUP_DIR:-/opt/myphotox/backups}"
HOST="${PGHOST:-127.0.0.1}"
PORT="${PGPORT:-5432}"
USER="${POSTGRES_USER:-myphotoxadmin}"
DB="${POSTGRES_DB:-myphotox}"
TESTDB="${TEST_DB:-myphotox_restore_test}"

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

SRC="${1:-$(ls -t "$BACKUP_DIR"/myphotox-*.dump | head -n1)}"
echo "== restore-test =="
echo "dump: $SRC"
ls -lh "$SRC"

PSQL_ADMIN=(psql --host="$HOST" --port="$PORT" --username="$USER" --dbname=postgres --no-psqlrc --set=ON_ERROR_STOP=1)
PSQL_PROD=(psql --host="$HOST" --port="$PORT" --username="$USER" --dbname="$DB" --no-psqlrc -tA)
PSQL_TEST=(psql --host="$HOST" --port="$PORT" --username="$USER" --dbname="$TESTDB" --no-psqlrc -tA)

"${PSQL_ADMIN[@]}" -c "DROP DATABASE IF EXISTS $TESTDB;" >/dev/null
"${PSQL_ADMIN[@]}" -c "CREATE DATABASE $TESTDB;" >/dev/null
pg_restore --host="$HOST" --port="$PORT" --username="$USER" --dbname="$TESTDB" \
  --no-owner --no-privileges --exit-on-error "$SRC"
echo "restore completed OK"

for t in photos albums files auth_users; do
  prod="$("${PSQL_PROD[@]}" -c "SELECT count(*) FROM $t;")"
  test="$("${PSQL_TEST[@]}" -c "SELECT count(*) FROM $t;")"
  echo "table $t: prod=$prod restore=$test"
  if [ "$prod" != "$test" ]; then
    echo "MISMATCH on $t" >&2
    exit 1
  fi
done
"${PSQL_ADMIN[@]}" -c "DROP DATABASE IF EXISTS $TESTDB;" >/dev/null
echo "restore verified OK (temporary database dropped)"
