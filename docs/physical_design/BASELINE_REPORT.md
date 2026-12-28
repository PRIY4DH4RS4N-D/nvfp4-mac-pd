# Phase 4 • SKY130 baseline report

**Completed, 27 December 2026.** Both 4×4 targets passed the configured checks. The selected scaled run is **baselineeco_20261228T002114Z**, built at 5d398ad with the two receiver diodes. The raw target is **raweco_20261228T001525Z**, built at b4cd602. Run IDs use UTC. All results are local. The selected scaled implementation supersedes the initial route for PPA comparisons.

[Interactive report and layouts](../../results/scaled_baseline.html) · [CSV](../../results/processed/baseline_ppa.csv) · [JSON](../../results/processed/baseline_ppa.json) · [Raw target](RAW_ARRAY.md) · [Architecture](../architecture/IMPLEMENTATION.md)

![Final KLayout readback of the scaled GDSII](../../results/figures/baselineeco_20261228T002114Z.png)

## Scope and workload

Both targets share exact signed E2M1 multiplication, 13-bit block accumulation and a 40 ns clock assumption. The raw macro delegates sequencing and consumes a new pair per PE on each enabled cycle. Its parallel outputs require a downstream capture path. The scaled implementation includes controller, 16 payload MACs, both operands' E4M3 block factors, a shared scale datapath, sixteen 56-bit sums and a serial output port. Tensor-level conversion, memory and host energy are external. The two synthetic workloads have different schedules, interfaces and input distributions. Their energy difference cannot be assigned to the scaler alone.

| Extracted or derived measure | Raw core | Block-scaled array |
|---|---:|---:|
| Die area (µm²) | 117,206 | 263,330 |
| Core area (µm²) | 105,416 | 245,708 |
| Non-fill cell area (µm²) | 35,410.2 | 102,216 |
| Utilization | 33.59% | 41.60% |
| Wirelength (µm) | 106,378 | 293,330 |
| Vias | 27,379 | 68,169 |
| Worst setup slack (ns) | +21.2535 | +13.9725 |
| Worst hold slack (ns) | +0.0564 | +0.0627 |
| Setup / hold TNS (ns) | 0 / 0 | 0 / 0 |
| Cycles per 256 MACs | 16 | 49 |
| Sustained MMAC/s at 25 MHz | 400 | 130.612 |
| VCD estimated power (mW) | 1.501795 | 3.264190 |
| Energy (pJ/MAC) | 3.7545 | 24.9915 |

## Physical path

[First mapping and physical stages](SCALED_BASELINE.md) and [repair history](SCALED_REPAIR.md) describe the preserved parent runs. [OpenLane configuration](../../physical_design/configs/baseline.json) and [SDC](../../constraints/baseline.sdc) apply throughout. SKY130A sky130_fd_sc_hd, Yosys AREA 0, 35% floorplan utilization, 45% placement density. Initial synthesis gave 7,287 cells and 86,377.84 µm². Final non-fill population was 13,440, including 1,185 sequential elements, 5,966 multi-input logic cells, 136 ordinary inverters, 1,528 repair buffers, 174 clock buffers, 109 clock inverters, 846 antenna cells and 3,496 taps. Another 17,074 fill cells occupy row gaps. The last global routing estimate showed 23.98% usage and zero overflow. Detailed routing converged from 3,982 violations to zero.

Typical rising clock latency spans 0.580425–0.844469 ns. Skew is 0.264043 ns. At max RC slow, the path from _12885_/CLK to _12653_/D arrived at 27.055573 ns against a 41.028030 ns requirement. Subtracting 1.406087 ns launch latency gives 25.649486 ns for clock-to-Q plus logic and interconnect. See 14-openroad-stapostpnr/max_ss_100C_1v60/max.rpt in the selected run. Worst hold was at max RC typical. This is one constrained point, without a maximum-frequency sweep.

[All nine corners](../../results/signoff/baselineeco_20261228T002114Z/corners.csv) passed setup, hold, capacitance, slew and fanout with no filtered unannotated nets. Magic and KLayout DRC, detailed-route DRC, layout XOR, antenna, critical connectivity and grid checks all returned zero errors. Netgen matched uniquely. KLayout read the final 507.825 × 518.545 µm top with 187 cell definitions. The eight reserved sign inputs have no loads. The strict general validator returns 2 for those connections. The boundary audit explicitly verifies the eight identities in both reports and rejects unexpected disconnections. Original checker findings remain visible.

## Power and derived metrics

TT 1.80 V, 25 °C and nominal extracted RC. Gate simulation compared 128 outputs from eight tiles (seed 419) over 392 cycles. OpenSTA annotated 32,810 pins. Estimated internal power 2.100620 mW, switching 1.163507 mW and leakage 63.289 nW. The 1.063825 mW clock group is included. The separate vectorless estimate was 2.974295 mW.

At 25 MHz the measured schedule gives 25 million × 2,048 / 392 = 130.612 million MAC/s, or 261.224 million operations/s counting two per MAC. Dividing 3.264190 mW by that rate gives 24.9915 pJ/MAC. Efficiency is 40.014 GMAC/s/W and die-area density 496.002 MMAC/s/mm². No claim of silicon power, delay-aware switching, full-chip IR integrity, foundry signoff or fabrication readiness. See [measurement limits](../KNOWN_LIMITATIONS.md).

## Reproduce and audit

Use the [installed environment](../../environment/INSTALLATION_GUIDE.md), run scripts/regression.sh, then follow the [raw](RAW_ARRAY.md) and [scaled](SCALED_REPAIR.md) implementation sequences. Keep each native run directory. Reproduce the final acceptance from the repository root with the actual paths for the new runs.

```bash
.venv/bin/python automation/audit_run.py results/processed/raweco_20261228T001525Z.json results/processed/baseline_ppa.json
sha256sum -c results/signoff/baselineeco_20261228T002114Z/layout.sha256
sha256sum -c results/signoff/raweco_20261228T001525Z/layout.sha256
```

The local archive layouts/NEXUS-FP4-phase4.zip contains 62 files plus a SHA-256 manifest. It includes the GDSII, DEF, mapped netlists, nominal SPEF, reports and layout views. Large artifacts remain outside Git. Full run databases and intermediate failed experiments are retained locally.
