#!/usr/bin/env bash
# Run only with explicit authority for one disposable cluster.
set -euo pipefail
umask 077
[[ $# == 2 && -d $1 && -d $2 ]]
tools=$(realpath "$1")
evidence=$(realpath "$2")
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."
(cd "$tools" && sha256sum --check <<'SUMS'
aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d  kind
6129359f4e1f3848a5572ccb0b26cf28b8ca08cef38c95a765b2f64a2c961a2f  kubectl
26fffd7bebba9097fb85088b1b2ff3d77d5e05c278ae8953cd9a385691d3d1e1  argocd.yaml
SUMS
)
export PATH="$tools:$PATH" PYTHONPATH="$PWD" KIND_EXPERIMENTAL_PROVIDER=docker
export P85_WORK P85_CLUSTER P85_IMAGE KUBECONFIG
P85_WORK=$(mktemp -d /tmp/aao-p85.XXXXXXXX)
suffix=${P85_WORK##*.}
P85_CLUSTER="aao-p85-${suffix,,}"
P85_IMAGE="adaptive-agentops-${P85_CLUSTER}:local"
KUBECONFIG="$P85_WORK/kubeconfig"
filter="label=io.x-k8s.kind.cluster=$P85_CLUSTER"
nodes=$(docker ps -aq --filter "$filter")
git_ids=$(docker ps -aq --filter "name=^${P85_CLUSTER}-git$")
images=$(docker image ls -q "$P85_IMAGE")
test -z "$nodes$git_ids$images"
cleanup() {
    local status=$?
    trap - EXIT
    git_ids=$(docker ps -aq --filter "name=^${P85_CLUSTER}-git$") || status=1
    if [[ -n "$git_ids" ]]; then docker rm -f "${P85_CLUSTER}-git" || status=1; fi
    kind delete cluster --name "$P85_CLUSTER" || status=1
    if docker image inspect "$P85_IMAGE" >/dev/null 2>&1; then
        docker image rm "$P85_IMAGE" || status=1
    fi
    local verified=true
    nodes=$(docker ps -aq --filter "$filter") || verified=false
    git_ids=$(docker ps -aq --filter "name=^${P85_CLUSTER}-git$") || verified=false
    images=$(docker image ls -q "$P85_IMAGE") || verified=false
    rm -rf -- "$P85_WORK" || verified=false
    if $verified && [[ -z "$nodes$git_ids$images" && ! -e "$P85_WORK" ]]; then
        printf 'Disposable cluster, Git container, tagged image and private work directory absent\n' | tee "$evidence/cleanup.txt"
    else
        status=1
    fi
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
docker build --file deploy/stage8/demo/Dockerfile --tag "$P85_IMAGE" .
kind create cluster --name "$P85_CLUSTER" --image kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5 --wait 120s
kind load docker-image --name "$P85_CLUSTER" "$P85_IMAGE"
kubectl version
python3 -u scripts/p85_lab.py "$evidence" "$P85_WORK" "$tools/argocd.yaml"
