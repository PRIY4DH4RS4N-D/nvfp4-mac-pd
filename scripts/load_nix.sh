# Source from a Bash script with strict mode enabled.
if ! command -v nix-shell >/dev/null; then
    profile=/nix/var/nix/profiles/default/etc/profile.d/nix-daemon.sh
    if [[ -r $profile ]]; then
        set +u
        . "$profile"
        set -u
    fi
    unset profile
fi
