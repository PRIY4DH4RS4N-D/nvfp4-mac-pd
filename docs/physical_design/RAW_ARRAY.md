# Raw 4×4 array physical record

The selected run is **raweco_20261228T001525Z**. Local GDSII is in `runs/raweco_20261228T001525Z/final/gds/fp4_mac_array.gds`. The [layout](../../results/figures/raweco_20261228T001525Z.png), [metrics](../../results/processed/raweco_20261228T001525Z.csv), [corner report](../../results/signoff/raweco_20261228T001525Z/corners.csv) and [checksum](../../results/signoff/raweco_20261228T001525Z/layout.sha256) are tracked. Run sha256sum -c on the checksum file from the Git root.

## Physical checks

OpenLane 2.3.10, SKY130A HD, AREA 0 synthesis, 35% requested core utilization and 45% placement target. KLayout read back fp4_mac_array with 154 definitions and a 337.035 × 347.755 µm bounding box. Die area 117,206 µm², core 105,416 µm², reported standard-cell area 35,410.2 µm² and utilization 33.59%. Routed wire length 106,378 µm with 27,379 vias.

The 40 ns constraint includes 0.25 ns uncertainty. Nine extracted corners gave +21.2535 ns worst setup slack, +0.0564 ns worst hold slack and zero TNS for both. The summary reports N/A for register-only setup. TT clock latency spread was 0.1793 ns. No slew, fanout, capacitance, antenna, disconnected pin, grid, layout XOR, detailed route, KLayout DRC or Magic DRC errors were reported. Netgen matched uniquely. No explicit package voltage source model or long-wire threshold was supplied.

## Functional replay and power

The final gate netlist passed 4,096 partial comparisons plus hold and clear. A 256-cycle continuous trace at 25 MHz covered 16 independent blocks with 16 MACs per cycle, giving 400 MMAC/s. At TT 1.80 V 25 °C, OpenSTA with nominal SPEF and 14,236 annotated pin activities estimated 1.501795 mW or 3.7545 pJ/MAC. The vectorless estimate was 1.372873 mW. Zero-delay cell simulation omits timing glitches. Tap, decap and fill cells lack Liberty power models here. No host, pads, external memory or block scaling are included.

## Reproduction

In the pinned environment, use each newly created run directory in the following sequence. The initial run recorded 2ec662b as HEAD while the raw configuration and launcher were staged. Commit 6ca6966 contains those exact additions. Use 38d788e or later for the first repair and b4cd602 or later for the local diode.

```bash
physical_design/scripts/run.sh raw
physical_design/scripts/raw_repair.sh runs/raw_20261228T000710Z
physical_design/scripts/diode.sh runs/rawfix_20261228T001203Z _4612_/B
scripts/review_raw.sh runs/raweco_20261228T001525Z
```

The first detailed route left three metal-1 antenna failures. Increasing the global routing antenna margin from 10 to 65 reduced the count to one. Net _2848_ had a side-area ratio of 417.72 against 400 at _4612_/B. A local diode, legalization and reroute cleared it. For a changed mapping, check the new post-route antenna summary before reusing any instance name. The first two reviews return status 2 for antenna exceptions. The selected review returned 0 with 66 metrics checked.
