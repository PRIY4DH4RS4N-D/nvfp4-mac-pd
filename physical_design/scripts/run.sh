#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
. scripts/load_build_tools.sh
export NEXUS_PDK_REV=0fe599b2afb6708d281543108caf8310912f54af
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare} OMP_NUM_THREADS=2
export QT_QPA_PLATFORM=offscreen
scripts/check_environment.sh
scripts/check_storage.sh 5
mkdir -p build
case ${1:-scaled} in
    scaled) config=baseline ;;
    raw) config=raw ;;
    *) exit 2 ;;
esac
tag=${1:-scaled}_$(date -u +%Y%m%dT%H%M%SZ)
git rev-parse HEAD > "build/$tag.commit"
openlane --manual-pdk --pdk sky130A --scl sky130_fd_sc_hd -j 2 --run-tag "$tag" --design-dir "$PWD" "physical_design/configs/$config.json" 2>&1 | tee "build/$tag.log"
