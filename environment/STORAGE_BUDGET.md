# Storage feasibility

32,085,848,064 available bytes / 2^30 = 29.88 GiB at inspection. Use df's available column because reserved filesystem blocks may be unavailable. Temporary extraction competes with persistent runs on this partition.

Proposed allocation ceilings in GiB, **not measured installation sizes**.

| Purpose | GiB |
|---|---:|
| OS and user headroom | 8 |
| One EDA distribution and development dependencies | 10 |
| One pinned SKY130 installation | 3 |
| Download and extraction scratch | 3 |
| Smoke test, simulations and retained baseline runs | 5 |
| Total | 29 |

Only 0.88 GiB unallocated beyond these envelopes. Phase 0 fits. Later work is conditionally feasible. Before provisioning compare official Nix and container options, check actual closure or unpacked layer sizes including caches and temporary copies, and remeasure df and du. Defer if peak incremental demand plus 8 GiB exceeds current available space. Rebudget if necessary. No second flow or alternative PDK.

Before every major run repeat the checks, estimate run growth from the last comparable run and include retained artifacts. Start with one run and two worker threads pending peak RSS measurements. Swap is emergency capacity. Preserve logs, reports, configuration, vectors and final layouts. Identify intermediate databases, waves and caches separately and obtain approval before any removal. Ignored files still consume disk.

Phase 1 recheck on 2026-12-27 found 32,073,220,096 bytes available (29.87 GiB). The 21 GiB incremental planning check passed. This leaves about 0.87 GiB above the reserve if all envelopes are consumed. The actual Nix closure size remains unknown. See the [installation guide](INSTALLATION_GUIDE.md).
