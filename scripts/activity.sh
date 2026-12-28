#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
netlist=$(realpath "$1")
lib=${PDK_ROOT:-$HOME/.volare}/sky130A/libs.ref/sky130_fd_sc_hd/verilog
dir=$(mktemp -d build/activity.XXXXXXXX)
echo "$dir"
.venv/bin/python -m verification.vectors.activity > "$dir/activity.hex"
iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY= -s activity -o "$dir/sim" \
    "$lib/primitives.v" "$lib/sky130_fd_sc_hd.v" "$netlist" verification/testbench/activity.sv
cd "$dir"
vvp sim | tee activity.log
grep -q '^PASS 128' activity.log
