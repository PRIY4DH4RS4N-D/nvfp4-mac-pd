#!/usr/bin/env bash
# Offline regression in the pinned devshell. Each suite must pass before the next.
set -euo pipefail
cd "$(dirname "$0")/.."
export NEXUS_PDK_REV=0fe599b2afb6708d281543108caf8310912f54af
. scripts/load_build_tools.sh
scripts/check_environment.sh
scripts/check_storage.sh 1
mkdir -p build
logdir=$(mktemp -d build/regression.XXXXXXXX)
echo "Reports in $logdir"
.venv/bin/python scripts/check_foundation.py
scripts/run_smoke.sh sim | tee "$logdir/smoke.log"
.venv/bin/python -m pytest -q verification/tests | tee "$logdir/reference.log"
mac=(rtl/arithmetic/*.sv rtl/baseline/*.sv)
array=("${mac[@]}" rtl/array/*.sv)
verilator --lint-only -Wall --top fp4_mac_baseline "${mac[@]}"
verilator --lint-only -Wall --top nexus_fp4_top "${array[@]}"
scripts/test_rtl.sh | tee "$logdir/mac.log"
yosys -Q -p "read_verilog -sv ${mac[*]}; hierarchy -check -top fp4_mac_baseline; synth -top fp4_mac_baseline; check -assert; stat" > "$logdir/mac.rpt"
yosys -Q -p "read_verilog -sv ${mac[*]}; prep -flatten -top fp4_multiplier_baseline; memory_map; sat -verify -set a 8 -prove p 0; sat -verify -set b 0 -prove p 0" > "$logdir/zero.rpt"
for m in 1 2 4; do
    for n in 1 2 4; do
        scripts/test_rtl.sh "$m" "$n" | tee "$logdir/array-${m}x${n}.log"
    done
done
scripts/test_scales.sh | tee "$logdir/scales.log"
scripts/raw_test.sh | tee "$logdir/raw.log"
ARRAY_TEST=verification.testbench.end_to_end scripts/test_rtl.sh 4 4 | tee "$logdir/host.log"
yosys -Q -p "read_verilog -sv ${array[*]}; synth -flatten -top nexus_fp4_top; check -assert; ltp -noff" > "$logdir/array.rpt"
echo "Regression passed. Physical reports require separate signoff checks."
