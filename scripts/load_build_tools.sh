# Use the installed Nix build inputs when the devshell omits them from PATH.
for dep in gnumake-4.4.1 gcc-wrapper-13.2.0; do
    paths=(/nix/store/*-"$dep"/bin)
    if [[ ${#paths[@]} == 1 && -d ${paths[0]} ]]; then
        export PATH="$PATH:${paths[0]}"
    fi
done
unset dep paths
