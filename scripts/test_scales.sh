#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
dir=$(mktemp -d build/scales.XXXXXXXX)
.venv/bin/python -m verification.vectors.scales > "$dir/scales.hex"
iverilog -g2012 -s scales -o "$dir/sim" rtl/arithmetic/*.sv rtl/baseline/*.sv rtl/array/*.sv verification/testbench/scales.sv
(cd "$dir"; vvp sim) | tee "$dir/result.txt"
grep -q '^PASS 16129' "$dir/result.txt"
