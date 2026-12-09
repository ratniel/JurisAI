#!/bin/sh
set -eu

repo=$(CDPATH= cd "$(dirname "$0")/.." && pwd)
tmp=${TMPDIR:-/tmp}/jurisai-dev-start-$$
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
mkdir -p "$tmp/bin"

cat >"$tmp/bin/docker" <<'MOCK'
#!/bin/sh
printf '%s\n' "$*" >>"$MOCK_LOG"
[ "$*" = 'compose version' ] && exit 0
[ "$*" = 'info' ] && exit 0
[ "$*" = 'compose exec -T mongodb mongosh --quiet --eval db.adminCommand("ping").ok' ] && { printf '1\n'; exit 0; }
case "$*" in
    'compose up -d --no-recreate qdrant') exit 0 ;;
    'compose ps --status running -q mongodb')
        case " ${RUNNING_SERVICES:-} " in *' mongodb '*) printf 'container-id\n';; esac
        exit 0 ;;
    'compose ps --status running -q qdrant') exit 0 ;;
    *) exit 1 ;;
esac
MOCK
cat >"$tmp/bin/bun" <<'MOCK'
#!/bin/sh
[ "$*" = 'run dev' ]
MOCK
cat >"$tmp/bin/uv" <<'MOCK'
#!/bin/sh
exit 0
MOCK
cat >"$tmp/bin/lsof" <<'MOCK'
#!/bin/sh
exit 1
MOCK
cat >"$tmp/bin/curl" <<'MOCK'
#!/bin/sh
exit 0
MOCK
chmod +x "$tmp/bin/"*

if ! MOCK_LOG="$tmp/docker.log" PATH="$tmp/bin:$PATH" RUNNING_SERVICES=mongodb "$repo/scripts/dev-start.sh" >/dev/null; then
    cat "$tmp/docker.log" >&2
    exit 1
fi
grep -qx 'compose up -d --no-recreate qdrant' "$tmp/docker.log"
! grep -q 'compose up .*mongodb' "$tmp/docker.log"
qdrant_check=$(grep -n 'compose ps --status running -q qdrant' "$tmp/docker.log" | cut -d: -f1)
first_start=$(grep -n 'compose up ' "$tmp/docker.log" | cut -d: -f1)
[ "$qdrant_check" -lt "$first_start" ]
printf '%s\n' 'dev-start mock check passed'
