# Research roadmap

Every transition requires evidence in the progress log and separate owner approval. Current authorization covers Phase 0 only.

| Phase | Objective | Exit evidence |
|---|---|---|
| 0 | Project foundation and research specification | Audit, sources, numeric contract, local commit |
| 1 | EDA environment and infrastructure | Pinned single stack, storage checks, counter simulation through SKY130 GDSII, timing and verification reports |
| 2 | NVFP4 mathematical reference model | 16 codes, 256 products, independent scaled oracle, seeded vectors |
| 3 | Baseline arithmetic RTL and verification | Cocotb equivalence, boundary and control tests, waves, lint and synthesis review |
| 4 | Baseline MAC array and initial physical implementation | Matrix and scaling tests, routed layout, STA, DRC/LVS status, reproducible PPA records |
| 5 | Multiplierless arithmetic optimization | Equivalent behavior and matched comparison |
| 6 | Block scaling and dataflow optimization | Scale precision, cycles and physical cost |
| 7 | Sparsity-aware power optimization | Controlled activity traces and overhead |
| 8 | Physical design-aware architectural optimization | Congestion, timing and floorplan comparisons |
| 9 | Automated PPA design space exploration | Reproducible sweeps including failures |
| 10 | AI workload benchmarking and validation | Accuracy, utilization and sustained throughput |
| 11 | Final research documentation and GitHub portfolio | Reproduction check, limitations and release review. Publication requires explicit permission. |

For each future run retain commit, configuration, tool and PDK versions, corner, constraints, activity source, seed, actual cycles, report paths and units. Record missing data explicitly. Compare like hardware boundaries under matched conditions. Divide estimated watts by sustained MAC/s for joules/MAC. Count two operations per MAC only when labeled. A clock target alone cannot establish maximum frequency.
