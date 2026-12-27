# NEXUS-FP4

**Physical Design-Aware PPA Optimization of a Blackwell-Inspired NVFP4 Tensor Accelerator Using Open-Source EDA Tools**

Independent SKY130 research design. The first comparison will isolate the cost of computing exact E2M1 dot products from the cost of applying both operands' block scales. No NVIDIA implementation details are assumed.

Start with the [design contract](docs/PROJECT_SPECIFICATION.md) and [public sources](docs/RESEARCH_REFERENCES.md). See the [roadmap](docs/PROJECT_ROADMAP.md), [decisions](docs/ENGINEERING_DECISIONS.md), [progress](docs/PROGRESS.md) and [limitations](docs/KNOWN_LIMITATIONS.md).

Phase 1 provisioning is blocked. See the [installation guide](environment/INSTALLATION_GUIDE.md) and [counter inspection record](docs/physical_design/SMOKE_TEST.md). Run `python3 scripts/check_foundation.py` from the repository root to check documentation and width bounds. With Make installed, `make check` runs the same checks and `make dirs` restores empty working directories after checkout. Git tracks files only.

Review the [system audit](environment/SYSTEM_AUDIT.md) and [storage plan](environment/STORAGE_BUDGET.md) before provisioning. No installation is part of Phase 0.

[MIT license](LICENSE)
