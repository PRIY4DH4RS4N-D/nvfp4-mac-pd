#!/usr/bin/env bash
# Replay an antenna repair from its pre-DRT database with receiver-specific diodes.
# Arguments: previous repair run, one or more instance/pin strings.
set -euo pipefail
cd "$(dirname "$0")/../.."
export NEXUS_PDK_REV=0fe599b2afb6708d281543108caf8310912f54af
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare} OMP_NUM_THREADS=4 QT_QPA_PLATFORM=offscreen
scripts/check_environment.sh
scripts/check_storage.sh 5
run=$1
shift
test $# -gt 0
state=("$run"/*-openroad-repairantennas/state_out.json)
export INPUT_DB=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["odb"])' "${state[0]}")
case "$INPUT_DB" in
    */fp4_mac_array.odb) config=raw; margin=65 ;;
    */nexus_fp4_top.odb) config=baseline; margin=50 ;;
    *) exit 2 ;;
esac
tag=${config}eco_$(date -u +%Y%m%dT%H%M%SZ)
git rev-parse HEAD > "build/$tag.commit"
cat "build/$(basename "$run").parent" > "build/$tag.parent"
echo "$run $*" > "build/$tag.eco"
export OUTPUT_DB="$PWD/build/$tag.odb" TARGETS="$*"
openroad -exit physical_design/scripts/diode.tcl | tee "build/$tag.placement"
python3 - "${state[0]}" "build/$tag.json" <<'PY'
import json,os,sys
s=json.load(open(sys.argv[1]))
s['odb']=os.environ['OUTPUT_DB']
with open(sys.argv[2],'w') as f:
    json.dump(s,f)
PY
openlane --manual-pdk --pdk sky130A --scl sky130_fd_sc_hd -j 2 --run-tag "$tag" \
    --design-dir "$PWD" --from OpenROAD.RepairAntennas --with-initial-state "build/$tag.json" \
    -c GRT_ANTENNA_MARGIN="$margin" -c GRT_ANTENNA_ITERS=3 -c DRT_THREADS=6 \
    -c KLAYOUT_DRC_THREADS=4 "physical_design/configs/$config.json" 2>&1 | tee "build/$tag.log"
