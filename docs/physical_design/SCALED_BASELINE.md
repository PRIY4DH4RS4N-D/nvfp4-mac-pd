# Scaled 4×4 implementation record

The original comparison point is **runs/scaled_20261227T182614Z** at commit **9a102e210b3fe2e591d4ec4f89f0a53d2b057f69**. The top is nexus_fp4_top. It includes both block-scale inputs, a shared scaler, 16 accumulators, transaction control and serial output. Excluded are input quantization, tensor factors, final binary32 conversion, memories, host and pads. This independently designed macro is an experimental baseline with physical exceptions.

[Dashboard](../../results/scaled_initial.html) · [CSV](../../results/processed/scaled_initial.csv) · [JSON](../../results/processed/scaled_initial.json) · [Corner data](../../results/signoff/scaled_20261227T182614Z/corners.csv) · [GDS checksum](../../results/signoff/scaled_20261227T182614Z/layout.sha256)

## Constraints and mapping

The 40 ns target (25 MHz) was selected for a conservative first pass given 65 generic logic levels after flattened synthesis. Both implementation and signoff use [the same SDC](../../constraints/baseline.sdc). The external interface assumes 20% of the period for maximum input/output budgets. Earliest input is 0.5 ns and downstream hold is 0.1 ns. Transition is 0.15 ns, receiver load 0.02 pF and clock uncertainty 0.25 ns, a provisional margin for jitter and modeling. No false or multicycle paths. These assumptions require review for integration.

| Evidence relative to the run | Interpretation |
|---|---|
| 06-yosys-synthesis/reports/stat.json | SKY130 HD AREA 0, 7,287 mapped cells, 1,185 flops and 6,102 others. Cell area 86,377.8432 µm². |
| 12-openroad-staprepnr/summary.rpt | Setup +14.4945 ns, hold −0.0336 ns before placement, with three hold failures. |
| 13-openroad-floorplan and 20-openroad-generatepdn | Square aspect target, 35% initial core utilization, rows and margins snapped to sites. Die 507.825 × 518.545 µm. Two supply networks, zero reported power-grid violations. |
| 27-openroad-globalplacement and 33-openroad-detailedplacement | Timing-driven placement, 45% target density leaves routing and buffer space. Estimated wirelength 202,438 µm after legalization. |
| 34-openroad-cts/cts.rpt | One clock root, 1,185 sinks, 155 inserted buffers. Subsequent repair changed the final clock buffer count. |
| 35-openroad-stamidpnr-1 and 36-openroad-resizertimingpostcts | With propagated clock arrivals the nominal hold slack was −0.0730 ns. Resizing and buffering restored positive signoff margins. |
| 38-openroad-globalrouting | 23.72% total resource use, 36.82% on met2, zero overflow. Layer averages do not capture local hot spots. |
| 43-openroad-detailedrouting | Five iteration counts 3,888 → 1,415 → 1,385 → 206 → 0. Final 289,837 µm signal wire and 66,282 vias. |
| 51-openroad-fillinsertion | 12,521 non-fill instances, including 3,496 taps, 31 antenna cells, 174 clock buffers, 109 clock inverters, 1,424 timing repair buffers and 1,185 sequential cells. Additional 17,153 fill instances. |
| final/metrics.json | Non-fill cell area 99,530.5 µm², core 245,708 µm², die 263,330 µm², utilization 40.5076%. |

## Timing, connectivity and rule checks

OpenRCX extracted min, nominal and max parasitics. OpenSTA combined those with slow 100 °C / 1.60 V, typical 25 °C / 1.80 V and fast −40 °C / 1.95 V libraries. All nine views reported zero setup and hold TNS and zero negative-slack endpoints. Worst setup slack +13.5452 ns occurred at max RC slow. Worst hold slack +0.04766 ns occurred at max RC typical. The worst setup path goes from _12885_/CLK via net104 and selector logic to _12653_/D. Arrival 27.485107 ns less 1.417251 ns launch clock latency gives 26.067856 ns of clock-to-Q plus combinational and interconnect delay. Required arrival was 41.030304 ns. See 54-openroad-stapostpnr/max_ss_100C_1v60/max.rpt. No frequency sweep was performed.

Typical rising-edge clock network latencies span 0.581445–0.846054 ns (0.264609 ns skew). The initial ideal-clock model omits the physical clock distribution. Propagated signoff paths include clock buffers and wiring.

KLayout and Magic DRC, routing DRC, LVS, XOR and critical connectivity each returned zero errors. Eight reserved scale sign inputs have no internal loads. The host must enforce positive-sign metadata. No EQY equivalence claim. Two distinct physical issues prevent signoff:

* The final post-route antenna checker found met1 side ratios 407.97, 834.50 and 402.19 against a limit of 400 on _03367_, _03559_ and _03909_. Inspect 45-openroad-checkantennas-1/reports/antenna.rpt. A gate may be damaged by charge collected during fabrication even when its geometry passes a DRC deck.
* At max RC slow, 436 slew checks and 14 capacitance checks failed. Slow nominal and minimum RC also had violations. Counts are per corner. Avoid adding counts across views because the same pin can recur. The library limit on _09366_/Y was 1.497941 ns and actual slew was 1.881665 ns. Meeting a clock target alone cannot clear a transition or load violation.

TritonRoute skipped unsupported LEF58 enclosure syntax. The flow had no explicit long-wire threshold or supply-source locations. Accordingly no IR-drop or fabrication readiness claim is made.

## Workload and energy

At one 4×4 tile per 49 cycles the measured simulation workload is 256 MACs per transaction, including start and drain. At the constrained rate this is 130.612 MMAC/s or 261.224 M operations/s counting multiply and add separately. Dividing by die area gives 496.002 MMAC/s/mm².

| TT nominal power | Internal | Switching | Leakage | Total |
|---|---:|---:|---:|---:|
| OpenLane vectorless | 1.9904 mW | 0.9740 mW | 64.27 nW | 2.9645 mW |
| OpenSTA VCD | 2.0917 mW | 1.1594 mW | 62.81 nW | 3.2512 mW |

Use the second row for energy. The 392-cycle, eight-tile gate replay at 25 MHz yielded 31,787 annotated pin activities. Clock group power was 1.0618 mW. Dividing total power by sustained MAC/s gives **24.892 pJ/MAC**, or 40.174 GMAC/s/W. The zero-delay trace omits delay-induced glitches. Some physical-only cells lack Liberty models. The input distribution is synthetic. These estimates do not measure silicon or full-system power.

## Reproduction

In the pinned OpenLane shell, start from the project root. Use a fresh run ID from the command output. Preserve all ignored build and runs directories for local reproducibility.

```bash
set -o pipefail
mkdir -p build
scripts/test_rtl.sh 4 4 | tee build/test4.log
physical_design/scripts/run.sh scaled
# Set RUN to the actual completed directory, e.g. runs/scaled_20261227T182614Z
scripts/routed_power.sh "$RUN"
.venv/bin/python automation/collect_metrics.py "$RUN" build/test4.log results/processed/scaled_initial
.venv/bin/python automation/physical_views.py "$RUN"
QT_QPA_PLATFORM=offscreen klayout -b -r physical_design/scripts/render_layout.rb -rd file="$RUN/final/gds/nexus_fp4_top.gds" -rd output=results/figures/scaled_klayout.png
.venv/bin/python automation/scaled_dashboard.py scaled_initial
.venv/bin/python automation/signoff.py "$RUN"
.venv/bin/python automation/validate_metrics.py results/processed/scaled_initial.json
```

Exit 2 from the last checks means exceptions are present. Review actual signoff logs. Derived metrics are workload-specific. The first run configuration left detailed-router and KLayout thread counts at flow defaults. Subsequent trials set them explicitly. Multithreaded routes can vary.
