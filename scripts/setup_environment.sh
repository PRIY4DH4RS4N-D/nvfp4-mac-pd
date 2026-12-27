#!/usr/bin/env bash
# Default is offline. Each modifying action requires explicit selection.
set -euo pipefail
cd "$(dirname "$0")/.."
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
    shell)
        : "${OPENLANE_SRC:?Set OPENLANE_SRC to an existing approved OpenLane checkout}"
        command -v nix-shell >/dev/null || { echo "Install approved Nix first"; exit 1; }
        tag=$(git -C "$OPENLANE_SRC" describe --tags --exact-match HEAD)
        [[ $tag == 2.3.10 || $tag == v2.3.10 ]] || { echo "Unexpected release $tag"; exit 1; }
        [[ -z $(git -C "$OPENLANE_SRC" status --porcelain) ]] || { echo "Checkout has local changes"; exit 1; }
        git -C "$OPENLANE_SRC" rev-parse HEAD
        scripts/check_storage.sh "${2:?Supply estimated peak additional GiB}"
        export NEXUS_ROOT=$PWD
        cd "$OPENLANE_SRC"
        exec nix-shell --max-jobs 1 --cores 2
        ;;
    *) echo "Expected plan, python, or shell PEAK_GIB" >&2; exit 2 ;;
esac
