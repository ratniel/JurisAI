#!/bin/sh
set -eu

fail() {
    printf 'make start: %s\n' "$1" >&2
    exit 1
}

for tool in docker bun uv lsof curl; do
    command -v "$tool" >/dev/null 2>&1 || fail "required command '$tool' was not found"
done

docker compose version >/dev/null 2>&1 || fail "Docker Compose is unavailable; install the Docker Compose v2 plugin"
docker info >/dev/null 2>&1 || fail "Docker daemon is unavailable; start Docker Desktop or the Docker service"

for port in 8000 5173; do
    if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
        fail "port $port is already in use; stop its owner before starting JurisAI"
    fi
done

mongodb_running=$(docker compose ps --status running -q mongodb) || fail "could not check MongoDB status"
qdrant_running=$(docker compose ps --status running -q qdrant) || fail "could not check Qdrant status"

for service in mongodb qdrant; do
    case "$service" in
        mongodb) running=$mongodb_running ;;
        qdrant) running=$qdrant_running ;;
    esac
    if [ -z "$running" ]; then
        printf 'Starting %s...\n' "$service"
        docker compose up -d --no-recreate "$service" || fail "could not start $service"
    else
        printf '%s is already running.\n' "$service"
    fi
done

wait_for() {
    name=$1
    attempt=0
    while [ "$attempt" -lt 30 ]; do
        if "$2"; then
            printf '%s is ready.\n' "$name"
            return 0
        fi
        attempt=$((attempt + 1))
        sleep 1
    done
    fail "$name did not become ready within 30 seconds; inspect it with 'make logs'"
}

mongodb_ready() {
    result=$(docker compose exec -T mongodb mongosh --quiet --eval 'db.adminCommand("ping").ok' 2>/dev/null) || return 1
    [ "$result" = 1 ]
}

qdrant_ready() {
    curl --fail --silent --output /dev/null http://127.0.0.1:6333/readyz
}

wait_for MongoDB mongodb_ready
wait_for Qdrant qdrant_ready
printf 'Starting the API and web app. Ctrl-C stops the app; MongoDB and Qdrant keep running.\n'
bun run dev
