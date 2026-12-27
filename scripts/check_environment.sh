#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/load_nix.sh
. scripts/load_build_tools.sh
failed=0
for tool in git python3 make gcc g++ tclsh nix-shell openlane yosys openroad sta verilator iverilog vvp klayout magic netgen; do
    if ! command -v "$tool"; then echo "MISSING $tool"; failed=1; fi
done
if [[ -x .venv/bin/python ]]; then
    .venv/bin/python -I - <<'PY' || failed=1
import cocotb, numpy, pytest
from pathlib import Path
from importlib.metadata import version
for line in Path("environment/requirements.txt").read_text().splitlines():
    if "==" in line:
        package, expected = line.split("==")
        actual = version(package)
        print(package, actual)
        if actual != expected:
            raise SystemExit(f"Expected {package} {expected}")
PY
else
    echo "MISSING verification .venv"
    failed=1
fi
pdk=${PDK_ROOT:-$HOME/.volare}/sky130A
echo "PDK path: $(realpath -m "$pdk")"
if [[ ! ${NEXUS_PDK_REV:-} =~ ^[0-9a-f]{40}$ || $(realpath -m "$pdk") != */"$NEXUS_PDK_REV"/sky130A ]]; then
    echo "Verify Volare revision against the pinned OpenLane checkout and set NEXUS_PDK_REV"
    failed=1
fi
for view in libs.tech/openlane/config.tcl libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef; do
    if [[ ! -s "$pdk/$view" ]]; then echo "MISSING $view"; failed=1; fi
done
if command -v openlane >/dev/null; then
    release=$(openlane --version) || exit 1
    echo "$release"
    [[ $release =~ (^|[^0-9])2\.3\.10([^0-9]|$) ]] || failed=1
fi
(( failed == 0 )) || { echo 'Environment incomplete' >&2; exit 1; }
echo "Prerequisites present. Simulation and physical checks still required."
