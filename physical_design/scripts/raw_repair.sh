#!/usr/bin/env bash
# Reuse raw placement, CTS and post-GRT sizing. Add diode margin before DRT.
set -euo pipefail
cd "$(dirname "$0")/../.."
export NEXUS_PDK_REV=0fe599b2afb6708d281543108caf8310912f54af
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare} OMP_NUM_THREADS=4 QT_QPA_PLATFORM=offscreen
scripts/check_environment.sh
scripts/check_storage.sh 5
state="$1/40-openroad-repairdesignpostgrt/state_out.json"
test -f "$state"
tag=rawfix_$(date -u +%Y%m%dT%H%M%SZ)
git rev-parse HEAD > "build/$tag.commit"
echo "$1" > "build/$tag.parent"
openlane --manual-pdk --pdk sky130A --scl sky130_fd_sc_hd -j 2 --run-tag "$tag" \
    --design-dir "$PWD" --from OpenROAD.RepairAntennas --with-initial-state "$state" \
    -c GRT_ANTENNA_MARGIN=65 -c GRT_ANTENNA_ITERS=6 -c DRT_THREADS=6 \
    -c KLAYOUT_DRC_THREADS=4 physical_design/configs/raw.json 2>&1 | tee "build/$tag.log"
