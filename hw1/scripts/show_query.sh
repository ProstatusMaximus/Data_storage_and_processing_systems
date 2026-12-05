#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
query_number="${1:?Usage: bash scripts/show_query.sh 01}"
if [[ ! "$query_number" =~ ^(0[1-9]|1[01])$ ]]; then
    echo 'Query must be 01..11' >&2
    exit 1
fi
clear
psql -X -v ON_ERROR_STOP=1 -P pager=off \
    -h "${PGHOST:-/private/tmp/sql-hw01-socket}" \
    -p "${PGPORT:-55432}" -d "${PGDATABASE:-hw01}" \
    -f "sql/previews/q${query_number}.psql"
