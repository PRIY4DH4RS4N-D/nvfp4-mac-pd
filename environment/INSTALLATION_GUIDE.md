# OpenLane 2 host environment

## Re-enter the installed environment

From the Git root run `scripts/setup_environment.sh shell 1` for the already cached shell, then `cd "$NEXUS_ROOT"` and `scripts/regression.sh`. For a new installation follow the sizing and bootstrap instructions below. The verification Python is .venv/bin/python, distinct from the tool distribution's interpreter. Use requirements.lock for the exact CPython 3.10 package set. Set NEXUS_PDK_REV from tools/openlane2/openlane/open_pdks_rev for a standalone environment check. The physical scripts set this value themselves.

## Selection and limits

[OpenLane installation overview](https://openlane2.readthedocs.io/en/stable/getting_started/installation_overview.html) recommends Nix. It exposes pinned tools in a shell without container path mapping. Docker would need a new daemon, image storage and bind mounts here. The project uses Nix only. Check the [upstream release history](https://github.com/chipfoundry/openlane2/blob/main/Changelog.md) for 2.3.10 and verify the release tag before fetching. Record the commit and locked dependencies before use.

[Linux instructions](https://openlane2.readthedocs.io/en/stable/getting_started/common/nix_installation/installation_linux.html) list 8 GiB minimum and 16 GiB recommended. The host reports 15 GiB total and about 9.1 GiB available. Plan a provisional 4–6 GiB working allowance for the small smoke run, one flow, two workers and one Nix build job. This is a budget, not a peak RSS measurement. Monitor free -h and process RSS. Stop to review if swapping or unexpected source builds occur.

[PDK management](https://openlane2.readthedocs.io/en/stable/usage/about_pdks.html) gives a general 700 MiB–1.5 GiB PDK range. Reserve 3 GiB for SKY130 plus separate scratch. The 10 GiB tool envelope is unconfirmed. Use scripts/setup_environment.sh plan for the full 21 GiB envelope. Recheck df and caches before each step with scripts/check_storage.sh PEAK_GIB, rounding additional peak including scratch upward. It conservatively checks each selected filesystem against the whole peak plus 8 GiB. Reassess separately if mount points change.

## Ordered provisioning gates

1. Obtain approval for privileged Nix provisioning, cache trust settings and matching Ubuntu python3-venv support. Follow the linked Linux guide, reviewing the Determinate installer and OpenLane Cachix URL and public key before execution. Avoid Ubuntu's old nix-bin. Do not install Docker alongside it.
2. Verify the upstream tag using git ls-remote --tags https://github.com/chipfoundry/openlane2.git. Clone only the selected release with --depth 1 --branch TAG into tools/openlane2 once. Set OPENLANE_SRC to its absolute path. Check git rev-parse HEAD and git status. Inspect shell.nix and lockfiles. From that directory run nix-shell --dry-run to estimate substitutes and unpacked size. Evaluation itself can fetch dependencies. If cache coverage or peak footprint is unknown, resolve before authorizing the large fetch.
3. After size review and download approval, run scripts/setup_environment.sh shell PEAK_GIB from the project. Inside the shell use cd "$NEXUS_ROOT". Check openlane --help, versions, tool coverage and cache paths. If tools are missing resolve only those using the same pinned Nix package set. Never mix a second OpenLane installation into the Python venv.
4. Outside the Nix shell use scripts/setup_environment.sh python after approval. It creates a local verification venv and checks wheel dependencies. Preserve the resolved dependency list. Reuse the same environment on subsequent runs.
5. Inspect the selected release's required open_pdks revision. With approval and adequate space, use its bundled Volare to enable only sky130 at that SHA. Check volare enable --help for the installed syntax. Export PDK_ROOT (default ~/.volare) and NEXUS_PDK_REV (40 hexadecimal characters). Verify the sky130A symlink and compare revision with the release requirement. The runner uses manual PDK mode after this check to avoid implicit downloads.
6. Run scripts/check_environment.sh and scripts/run_smoke.sh sim inside the shell. Require all 262 directed comparisons. Only after a pass, run scripts/run_smoke.sh flow PEAK_GIB. It repeats simulation, checks dependencies and starts a new run. Preserve build/counter.* and environment/smoke/runs locally. Record the actual run ID and artifacts in the [inspection record](../docs/physical_design/SMOKE_TEST.md).

Setup defaults to an offline plan. The python and shell actions may download software. No automatic OS installation, source replacement, cache pruning or run deletion is performed.

## Host bootstrap shortcut

From the project root on a network-enabled Ubuntu host, run `./scripts/bootstrap_host.sh` as the regular user. This implements the initial provisioning steps above, including tag verification, isolated Python dependencies and the official Nix installer with the OpenLane cache. Review installer prompts. Existing Nix installations are preserved and must already have cache access. After a new Nix installation open a new terminal and rerun from the same directory. The last step writes the Nix dry-run output to build/nix-plan.* for size review. The bootstrap itself stops before the flow download. Provisioning was completed on the connected Ubuntu host. The dependency estimate needs access to api.flakehub.com.
