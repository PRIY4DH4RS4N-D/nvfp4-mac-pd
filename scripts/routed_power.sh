#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare}
export NETLIST="$1/final/nl/nexus_fp4_top.nl.v"
export SPEF="$1/final/spef/nom/nexus_fp4_top.nom.spef"
scripts/check_storage.sh 1
scripts/activity.sh "$NETLIST" | tee "build/$(basename "$1").sim"
export TRACE=$(head -1 "build/$(basename "$1").sim")/activity.vcd
sta -no_init -exit physical_design/scripts/power.tcl | tee "build/$(basename "$1").power"
