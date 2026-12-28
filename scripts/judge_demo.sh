#!/usr/bin/env bash
# Quick live checks on the provisioned Ubuntu workstation, no downloads.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v iverilog >/dev/null; then
    bins=(/nix/store/*-devshell-dir/bin)
    for bin in "${bins[@]}"; do
        if [[ -x "$bin/iverilog" && -x "$bin/yosys" ]]; then
            export PATH="$bin:$PATH"
            break
        fi
    done
fi
mkdir -p build
out=$(mktemp -d build/judge.XXXXXXXX)
echo "Live tests in $out"
run_test() {
    local label=$1
    shift
    if ! "$@" >"$out/$label.txt" 2>&1; then
        tail -40 "$out/$label.txt"
        exit 1
    fi
    echo "$label"
    grep -E 'TESTS=|case=(2|13) blocks=|^PASS |[0-9]+ passed' "$out/$label.txt"
}
run_test reference .venv/bin/python -m pytest -q verification/tests
run_test mac scripts/test_rtl.sh
run_test array scripts/test_rtl.sh 4 4
run_test scales scripts/test_scales.sh
run_test raw scripts/raw_test.sh
run_test tensor env ARRAY_TEST=verification.testbench.end_to_end scripts/test_rtl.sh 4 4
verilator --lint-only -Wall --top nexus_fp4_top rtl/{arithmetic,baseline,array}/*.sv
echo 'Verilator lint passed'
yosys -Q -p 'read_verilog -sv rtl/arithmetic/*.sv rtl/baseline/*.sv; synth -top fp4_mac_baseline; check -assert; stat' > "$out/yosys.txt"
grep -E 'Number of cells:|Found and reported' "$out/yosys.txt" | tail -1
echo 'Auditing previously routed layouts and archived measurements'
.venv/bin/python automation/audit_run.py results/processed/{raweco_20261228T001525Z,baseline_ppa}.json
.venv/bin/python - <<'PY'
import json
for name in ('raweco_20261228T001525Z','baseline_ppa'):
    r=json.load(open('results/processed/'+name+'.json'))
    m={k:v['value'] for k,v in r['metrics'].items()}
    print(r['run'])
    for k,f,u in [('design__instance__area__stdcell',1,'um2'),('timing__setup__ws',1,'ns'),('timing__hold__ws',1,'ns'),('vcd_total_total',1000,'mW'),('sustained_mac_rate',1e-6,'MMAC/s'),('energy_per_mac',1,'pJ/MAC')]:
        print(f'{k:35} {m[k]*f:12.4f} {u}')
PY
