# Engineering decisions · 2026-12-27

| ID | Decision and rationale | Revisit when |
|---|---|---|
| 001 | Use a nested local main branch because the workspace root's .git is read-only. MIT selected by owner. Use collective attribution and a local project author because no Git identity was configured. | Before external release |
| 002 | Prefer one pinned OpenLane 2 stack with SKY130. Duplicate binaries and PDKs consume the same small filesystem. Leave Nix versus container open for official compatibility and size checks. | Phase 1 |
| 003 | Use exact fixed point. FP16 cannot span the scaled worst case and FP32 cannot preserve every low bit across mixed scales. Exact integer addition is order independent within bounds. Wider registers and adders may cost area and timing. | After mapped results |
| 004 | Provisionally cap K at 4096 for 256 aligned groups and an 8-bit count-minus-one field. Each doubling of maximum groups costs one more sum bit. This is a research envelope, not a workload requirement. | Benchmark selection |
| 005 | Start with parallel output-stationary broadcast. Eight nibbles feed 16 PEs per active 4×4 cycle. A systolic mesh can shorten wires but introduces skew and fill cycles. Replicated tiles need more buffering and control. | Phase 4 selection and later congestion review |
| 006 | Serialize scaling to isolate its cost and avoid 16 parallel wide multipliers. Accept input stalls and possible long scale paths. Keep tensor multiplication external to avoid an early floating-point unit. | Phase 4 timing and Phase 6 |
| 007 | Use deterministic nearest-even conversion and explicit tiny-scale floors to prevent division by zero. Record any deviation from vendor recipes. | Phase 2 independent comparisons |
| 008 | Phase 1 selects Nix for native access to OpenLane tools and dependency pinning. Docker is absent and would require separate daemon and mount setup. Target 2.3.10 and SKY130A HD. | Verify upstream tag, cache coverage, release PDK revision and peak disk use before downloading the flow. |
