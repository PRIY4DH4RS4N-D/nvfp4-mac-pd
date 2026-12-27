#!/usr/bin/env bash
# Argument is additional peak space in whole GiB, including temporary files.
set -euo pipefail
cd "$(dirname "$0")/.."
peak=${1:-0}
[[ $peak =~ ^(0|[1-9][0-9]{0,4})$ ]] || { echo "Expected 0..99999 GiB" >&2; exit 2; }
df -h . "${TMPDIR:-/tmp}" "$HOME" /
free -h
for path in "$HOME/.cache" "${PDK_ROOT:-$HOME/.volare}" "$HOME/.ciel" /nix/store tools .venv environment/smoke/runs; do
    if [[ -d $path ]]; then du -sh "$path"; fi
done
# All selected install locations currently share the root partition.
for path in . "${TMPDIR:-/tmp}" "$HOME" / "${PDK_ROOT:-$HOME/.volare}" /nix; do
    while [[ ! -d $path ]]; do path=$(dirname "$path"); done
    available=$(df -B1 --output=avail "$path" | tail -1)
    if (( available < (8 + peak) * 1073741824 )); then
        echo "Insufficient space at $path for $peak GiB plus 8 GiB reserve" >&2
        exit 1
    fi
done
echo "Space check passed for $peak GiB incremental demand plus 8 GiB reserve"
