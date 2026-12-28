#!/usr/bin/env bash
# Generate per-run raw-array reports without overwriting previous routes.
set -euo pipefail
cd "$(dirname "$0")/.."
run=${1:?Supply completed raw run path}
tag=$(basename "$run")
gds="$run/final/gds/fp4_mac_array.gds"
test -s "$gds"
mkdir -p results/figures
scripts/raw_test.sh "$run"
.venv/bin/python automation/collect_metrics.py "$run" "build/$tag.sim" "results/processed/$tag"
QT_QPA_PLATFORM=offscreen klayout -b -r physical_design/scripts/render_layout.rb \
    -rd expected=fp4_mac_array -rd file="$gds" -rd output="results/figures/$tag.png"
status=0
.venv/bin/python automation/signoff.py "$run" || status=$?
.venv/bin/python automation/validate_metrics.py "results/processed/$tag.json"
exit "$status"
