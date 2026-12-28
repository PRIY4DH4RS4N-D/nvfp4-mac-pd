#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
dir=$(mktemp -d build/raw-test.XXXXXXXX)
echo "$dir"
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare}
lib=$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog
files=(rtl/arithmetic/fp4_decoder.sv rtl/baseline/fp4_multiplier_baseline.sv rtl/array/{fp4_pe,fp4_mac_array}.sv)
if [[ $# == 1 ]]; then
    export NETLIST="$1/final/nl/fp4_mac_array.nl.v"
    export SPEF="$1/final/spef/nom/fp4_mac_array.nom.spef"
    files=("$lib/primitives.v" "$lib/sky130_fd_sc_hd.v" "$NETLIST")
fi
.venv/bin/python -m verification.vectors.raw > "$dir/raw.hex"
iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY= -s raw -o "$dir/sim" "${files[@]}" verification/testbench/raw.sv
(cd "$dir"; vvp sim) | tee "$dir/test.log"
grep -q '^PASS 4096' "$dir/test.log"
if [[ $# == 1 ]]; then
    cp "$dir/test.log" "build/$(basename "$1").sim"
    export TRACE="$dir/raw.vcd"
    sta -no_init -exit physical_design/scripts/raw_power.tcl 2>&1 | tee "build/$(basename "$1").power"
fi
