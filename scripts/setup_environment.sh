#!/usr/bin/env bash
# Default is offline. Each modifying action requires explicit selection.
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/load_nix.sh
case ${1:-plan} in
    plan)
        scripts/check_storage.sh 21
        for tool in git curl python3 nix-shell; do command -v "$tool" || echo "Missing $tool"; done
        python3 -c 'import venv, ensurepip' 2>/dev/null || echo "Python venv bootstrap unavailable"
        echo "Planning only. See environment/INSTALLATION_GUIDE.md before provisioning."
        ;;
    python)
        scripts/check_storage.sh 1
        if [[ ! -e .venv ]]; then
            python3 -c 'import ensurepip, venv'
            python3 -m venv .venv
        fi
        [[ -f .venv/pyvenv.cfg && -x .venv/bin/python ]] || { echo "Incomplete .venv"; exit 1; }
        .venv/bin/python -I -m pip install --only-binary=:all: -r environment/requirements.txt
        .venv/bin/python -I -m pip check
        ;;
    estimate|shell)
        OPENLANE_SRC=${OPENLANE_SRC:-$PWD/tools/openlane2}
        command -v nix-shell >/dev/null || { echo "Install approved Nix first"; exit 1; }
        tag=$(git -C "$OPENLANE_SRC" describe --tags --exact-match HEAD)
        [[ $tag == 2.3.10 || $tag == v2.3.10 ]] || { echo "Unexpected release $tag"; exit 1; }
        [[ -z $(git -C "$OPENLANE_SRC" status --porcelain) ]] || { echo "Checkout has local changes"; exit 1; }
        revision=$(git -C "$OPENLANE_SRC" rev-parse HEAD)
        [[ $revision == b89f7866fd3d19da470220baf89d0e7804962941 ]] || { echo "Unexpected revision $revision"; exit 1; }
        echo "OpenLane $tag $revision"
        nix-shell --version
        if [[ $1 == estimate ]]; then
            scripts/check_storage.sh 3
            mkdir -p build
            log=$(mktemp build/nix-plan.XXXXXXXX)
            echo "Nix dependency estimate: $log"
            (cd "$OPENLANE_SRC" && nix-shell --dry-run --max-jobs 1 --cores 2) 2>&1 | tee "$log"
            exit 0
        fi
        scripts/check_storage.sh "${2:?Supply estimated peak additional GiB}"
        export NEXUS_ROOT=$PWD
        cd "$OPENLANE_SRC"
        exec nix-shell --max-jobs 1 --cores 2
        ;;
    *) echo "Expected plan, python, estimate, or shell PEAK_GIB" >&2; exit 2 ;;
esac
