#!/usr/bin/env bash
# Run as the normal Ubuntu user. Only the OS and Nix installers use sudo.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $EUID != 0 ]] || { echo "Run as a regular user" >&2; exit 1; }
scripts/check_storage.sh 21
source_url=https://github.com/chipfoundry/openlane2.git
installer=https://install.determinate.systems/nix
src="$PWD/tools/openlane2"
for host in github.com openlane.cachix.org cache.nixos.org pypi.org; do
    getent ahosts "$host" >/dev/null || { echo "Cannot resolve $host. No installation attempted." >&2; exit 1; }
done
refs=$(git ls-remote --tags --refs "$source_url" refs/tags/2.3.10 refs/tags/v2.3.10)
tag=$(awk 'NR==1 {sub("refs/tags/","",$2); print $2}' <<<"$refs")
[[ $tag == 2.3.10 || $tag == v2.3.10 ]] || { echo "Release tag unavailable"; exit 1; }
if [[ ! -e "$src" ]]; then
    mkdir -p tools
    git clone --depth 1 --branch "$tag" "$source_url" "$src"
fi
[[ $(git -C "$src" remote get-url origin) == "$source_url" &&
   $(git -C "$src" rev-parse "refs/tags/$tag") == "${refs%%[[:space:]]*}" &&
   $(git -C "$src" rev-parse HEAD) == $(git -C "$src" rev-list -1 "$tag") &&
   -z $(git -C "$src" status --porcelain) ]] || { echo "Checkout mismatch. Existing files preserved."; exit 1; }
git -C "$src" log -1 --format='%H %s'
if ! python3 -c 'import venv, ensurepip' 2>/dev/null; then
    sudo apt-get update
    sudo apt-get --no-remove install python3-venv
fi
scripts/setup_environment.sh python
if ! command -v nix-shell >/dev/null; then
    if [[ -e /nix ]]; then
        echo "Existing /nix detected. Open a fresh login shell and check nix-shell."
        exit 1
    fi
    scripts/check_storage.sh 3
    file=$(mktemp tools/nix-installer.XXXXXXXX)
    curl --proto '=https' --proto-redir '=https' --tlsv1.2 -fsSL "$installer" -o "$file"
    sha256sum "$file"
    sh "$file" install --extra-conf 'extra-substituters = https://openlane.cachix.org
extra-trusted-public-keys = openlane.cachix.org-1:qqdwh+QMNGmZAuyeQJTH9ErW57OWSvdtuwfBKdS254E='
    echo "Open a new terminal and rerun scripts/bootstrap_host.sh to estimate the flow size."
    exit 0
fi
scripts/check_storage.sh 3
mkdir -p build
log=$(mktemp build/nix-plan.XXXXXXXX)
echo "Nix dependency estimate: $log"
(cd "$src" && nix-shell --dry-run --max-jobs 1 --cores 2) 2>&1 | tee "$log"
echo "Review substitutes, build requirements and unpacked size before entering the shell."
