#!/usr/bin/env bash
set -euo pipefail
umask 077

main() {
    cd "$(dirname "$(readlink -f "$0")")"
    git pull --ff-only
    
    mkdir -p "$HOME/backup/pre-deploy"
    docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > "$HOME/backup/pre-deploy/db.dump"

    docker compose up -d --build
    docker compose exec -T backend alembic upgrade head
    docker compose restart caddy
}

main "$@"
exit