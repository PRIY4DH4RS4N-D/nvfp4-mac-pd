#!/usr/bin/env bash
# Capture functional and physical evidence without overwriting baseline_ppa.
set -euo pipefail
cd "$(dirname "$0")/.."
run=${1:?Supply completed run path}
tag=$(basename "$run")
[[ $tag == repair_* || $tag == scaled_* || $tag == baselineeco_* ]] || exit 2
grep -q 'Flow complete' "$run/flow.log"
test -s "$run/final/gds/nexus_fp4_top.gds"
scripts/routed_power.sh "$run"
.venv/bin/python automation/collect_metrics.py "$run" "${2:-build/test4.log}" "results/processed/$tag"
QT_QPA_PLATFORM=offscreen klayout -b -r physical_design/scripts/render_layout.rb \
    -rd file="$run/final/gds/nexus_fp4_top.gds" -rd output="results/figures/$tag.png"
status=0
.venv/bin/python automation/signoff.py "$run" || status=$?
if [[ $status != 0 && $status != 2 ]]; then exit "$status"; fi
.venv/bin/python automation/validate_metrics.py "results/processed/$tag.json" || exit $?
exit "$status"
