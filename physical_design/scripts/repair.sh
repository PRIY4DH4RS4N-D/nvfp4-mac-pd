#!/usr/bin/env bash
# Replay post-global-routing stages using routed parasitics and slow libraries.
set -euo pipefail
cd "$(dirname "$0")/../.."
export NEXUS_PDK_REV=0fe599b2afb6708d281543108caf8310912f54af
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare} OMP_NUM_THREADS=2 QT_QPA_PLATFORM=offscreen
scripts/check_environment.sh
scripts/check_storage.sh 5
case ${2:-first} in
    first) margin=40; antenna=50; workers=4 ;;
    guard) margin=55; antenna=75; workers=8 ;;
    *) exit 2 ;;
esac
tag=repair_$(date -u +%Y%m%dT%H%M%SZ)
git rev-parse HEAD > "build/$tag.commit"
echo "$1" > "build/$tag.parent"
openlane --manual-pdk --pdk sky130A --scl sky130_fd_sc_hd -j 2 --run-tag "$tag" \
  --design-dir "$PWD" --from OpenROAD.RepairDesignPostGRT \
  --with-initial-state "$1"/38-openroad-globalrouting/state_out.json \
  -c RUN_POST_GRT_DESIGN_REPAIR=true -c RSZ_CORNERS=max_ss_100C_1v60 -c GRT_ANTENNA_MARGIN="$antenna" -c GRT_ANTENNA_ITERS=6 \
  -c GRT_DESIGN_REPAIR_MAX_SLEW_PCT="$margin" -c GRT_DESIGN_REPAIR_MAX_CAP_PCT="$margin" \
  -c KLAYOUT_DRC_THREADS=4 -c DRT_THREADS="$workers" physical_design/configs/baseline.json 2>&1 | tee "build/$tag.log"
