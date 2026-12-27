#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/load_build_tools.sh
export PDK_ROOT=${PDK_ROOT:-$HOME/.volare}
export NEXUS_PDK_REV
NEXUS_PDK_REV=$(cat tools/openlane2/openlane/open_pdks_rev)
[[ $NEXUS_PDK_REV == 0fe599b2afb6708d281543108caf8310912f54af ]] || exit 1
scripts/check_storage.sh 6
if [[ $(realpath -m "$PDK_ROOT/sky130A") != */"$NEXUS_PDK_REV"/sky130A ]]; then
    volare enable --pdk-root "$PDK_ROOT" --pdk sky130 "$NEXUS_PDK_REV"
fi
scripts/run_smoke.sh flow 3
