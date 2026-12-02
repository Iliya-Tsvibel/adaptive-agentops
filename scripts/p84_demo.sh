#!/usr/bin/env bash
set -euo pipefail
umask 077

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export P84_PORT=${P84_PORT:-8048}
[[ $P84_PORT =~ ^[1-9][0-9]{3,4}$ ]] && (( P84_PORT <= 65535 ))
start() {
    command -v openssl >/dev/null
    export P84_STATE
    P84_STATE=$(mktemp -d /tmp/aao-p84.XXXXXXXX)
    export P84_PROJECT="p84_${P84_STATE##*.}"
    P84_PROJECT=${P84_PROJECT,,}
    printf '%s\n' "$P84_PROJECT" > "$P84_STATE/project"
    printf '%s\n' "$P84_PORT" > "$P84_STATE/port"
    echo "Demo state: $P84_STATE"
}
compose() {
    docker compose --project-name "$P84_PROJECT" -f "$root/deploy/stage8/demo/compose.yaml" "$@"
}
prepare() {
    local role link from to
    for role in operator agent gateway reader; do
        mkdir "$P84_STATE/$role"
        printf '%s\n' "$role" > "$P84_STATE/$role/role"
        if [[ $role != operator ]]; then
            openssl req -x509 -newkey rsa:2048 -sha256 -nodes -days 1 \
                -subj "/CN=$role" -addext "subjectAltName=DNS:$role" \
                -keyout "$P84_STATE/$role/server.key" -out "$P84_STATE/$role/server.crt" \
                2>"$P84_STATE/tls-setup.log"
        fi
    done
    for link in operator-agent operator-gateway agent-gateway gateway-reader; do
        from=${link%-*}
        to=${link#*-}
        openssl rand -hex 32 > "$P84_STATE/$from/$link"
        cp "$P84_STATE/$from/$link" "$P84_STATE/$to/$link"
        cp "$P84_STATE/$to/server.crt" "$P84_STATE/$from/$to.crt"
    done
    openssl rand -hex 32 > "$P84_STATE/operator/browser"
    chmod 755 "$P84_STATE"/{operator,agent,gateway,reader}
    chmod 444 "$P84_STATE"/{operator,agent,gateway,reader}/*
}
load() {
    export P84_STATE=$1
    [[ $P84_STATE =~ ^/tmp/aao-p84\.[A-Za-z0-9]{8}$ && -d $P84_STATE && ! -L $P84_STATE && -O $P84_STATE ]]
    export P84_PROJECT
    P84_PROJECT="p84_${P84_STATE##*.}"
    P84_PROJECT=${P84_PROJECT,,}
    [[ $(cat "$P84_STATE/project") == "$P84_PROJECT" ]]
    P84_PORT=$(cat "$P84_STATE/port")
}
down() {
    compose down --timeout 8 --remove-orphans --volumes --rmi local
    local filter="label=com.docker.compose.project=$P84_PROJECT"
    local containers networks volumes images
    containers=$(docker ps -aq --filter "$filter")
    networks=$(docker network ls -q --filter "$filter")
    volumes=$(docker volume ls -q --filter "$filter")
    images=$(docker image ls -q --filter "reference=$P84_PROJECT-runtime:latest")
    [[ -z $containers && -z $networks && -z $volumes && -z $images ]] || return 1
    rm -rf -- "$P84_STATE"
    [[ ! -e $P84_STATE ]] || return 1
    echo "Demo containers, networks, volumes, project image tag and state directory absent"
}

case "${1:-up}" in
    up)
        start
        trap 'echo "Startup interrupted. Cleanup: bash scripts/p84_demo.sh down $P84_STATE" >&2' ERR
        prepare
        compose build operator
        compose up -d --no-build --wait --wait-timeout 100
        echo "Open http://127.0.0.1:$P84_PORT and paste the key from $P84_STATE/operator/browser"
        echo "Cleanup: bash scripts/p84_demo.sh down $P84_STATE"
        ;;
    smoke)
        [[ $# == 2 && -d $2 ]] || { echo 'Usage: p84_demo.sh smoke EXISTING_EVIDENCE_DIRECTORY' >&2; exit 2; }
        evidence=$(cd -- "$2" && pwd)
        start
        trap 'rc=$?; trap - EXIT; down || rc=1; exit "$rc"' EXIT
        prepare
        compose build operator
        compose up -d --no-build --wait --wait-timeout 100
        python3 -I "$root/scripts/p84_smoke.py" "$root/deploy/stage8/demo/compose.yaml" "$evidence"
        ;;
    down)
        [[ $# == 2 ]]
        load "$2"
        down
        ;;
    *)
        echo 'Usage: p84_demo.sh [up | down STATE_DIRECTORY | smoke EVIDENCE_DIRECTORY]' >&2
        exit 2
        ;;
esac
