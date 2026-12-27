#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:-sim}
[[ $mode == sim || $mode == flow ]] || exit 2
scripts/check_storage.sh 1
for tool in iverilog vvp; do command -v "$tool" || { echo "Missing $tool"; exit 1; }; done
mkdir -p build
work=$(mktemp -d build/counter.XXXXXXXX)
echo "Simulation artifacts in $work"
iverilog -g2012 -Wall -s tb_counter -o "$work/counter.vvp" \
    environment/smoke/{counter.v,tb_counter.sv} 2>&1 | tee "$work/compile.log"
vvp "$work/counter.vvp" 2>&1 | tee "$work/simulation.log"
grep -qx 'PASS 262 counter checks' "$work/simulation.log"
if [[ $mode == flow ]]; then
    scripts/check_environment.sh
    scripts/check_storage.sh "${2:?Supply peak additional GiB for flow}"
    export PDK_ROOT=${PDK_ROOT:-$HOME/.volare}
    export OMP_NUM_THREADS=2
    openlane --manual-pdk --pdk sky130A --scl sky130_fd_sc_hd -j 2 \
        environment/smoke/config.json 2>&1 | tee "$work/flow.log"
fi
