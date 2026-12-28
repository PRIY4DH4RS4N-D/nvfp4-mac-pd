# NEXUS-FP4

GitHub repository: [nvfp4-mac-pd](https://github.com/PRIY4DH4RS4N-D/nvfp4-mac-pd)

**Physical Design-Aware PPA Optimization of a Blackwell-Inspired NVFP4 Tensor Accelerator Using Open-Source EDA Tools**

Independent SKY130 research design. Two physical targets expose the cost of exact E2M1 dot products and the additional logic for block scaling and serial output. No NVIDIA implementation details are assumed.

Start with the [design contract](docs/PROJECT_SPECIFICATION.md) and [public sources](docs/RESEARCH_REFERENCES.md). See the [roadmap](docs/PROJECT_ROADMAP.md), [decisions](docs/ENGINEERING_DECISIONS.md), [progress](docs/PROGRESS.md) and [limitations](docs/KNOWN_LIMITATIONS.md).

[Four-page technical paper (PDF)](reports/NEXUS-FP4.pdf) · [Five-minute judge demo](reports/JUDGE_DEMO.md) · [Live test script](scripts/judge_demo.sh)

## Results and reproduction

Phases 0–4 are complete. See the [final baseline report](docs/physical_design/BASELINE_REPORT.md) and the [Phase 4 layout handoff](docs/physical_design/PHASE4_PACKAGE.md) for both final SKY130 designs, verified PPA, the local ZIP and its checksum.

The [scaled baseline record](docs/physical_design/SCALED_BASELINE.md) covers the first SKY130 route, including open antenna and electrical issues. See the [physical dashboard](results/scaled_baseline.html), [implementation notes](docs/architecture/IMPLEMENTATION.md), [array tests](docs/verification/ARRAY.md) and [counter smoke test](docs/physical_design/SMOKE_TEST.md). The first design is an experimental macro. Tensor quantization and the final FP32 factors run on the host.

Read the [installation guide](environment/INSTALLATION_GUIDE.md), [inventory](environment/TOOL_VERSIONS.md) and [storage plan](environment/STORAGE_BUDGET.md). In the pinned Nix shell, run `scripts/regression.sh` from this directory. The offline foundation check alone needs only `python3 scripts/check_foundation.py`. Use `make dirs` to restore empty working directories after checkout. Large layouts, traces, temporary databases and tool installations stay local.

[MIT license](LICENSE)
