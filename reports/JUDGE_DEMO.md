# NEXUS-FP4 judge demonstration

## Before the presentation

Use the provisioned Ubuntu laptop. Open the [paper](NEXUS-FP4.pdf), [scaled layout](../results/figures/baselineeco_20261228T002114Z.png), [raw layout](../results/figures/raweco_20261228T001525Z.png) and [repair history](../docs/physical_design/SCALED_REPAIR.md). Set terminal text to a readable size. Rehearse the command below once. The live script uses local tools, the Python venv, the implementation databases and build records. A fresh GitHub checkout contains the archived evidence and source but omits those large working files.

## 0:00–0:40 | Introduce the question

> I built two 4 by 4 arithmetic macros to answer a hardware question. When each group of sixteen four-bit values has its own scale, how can we add the products exactly, and what does that cost in hardware? I started with sixteen parallel multiply–accumulate units, then added a shared block scaler and wider result storage. I verified both designs from RTL through routed SKY130 layouts. The measurements are from simulation and physical design tools. No chip has been fabricated.

## 0:40–1:45 | Show one calculation and the RTL

```bash
cd /home/pd/NEXUS-FP4/project
cat rtl/arithmetic/fp4_decoder.sv rtl/baseline/fp4_multiplier_baseline.sv
cat rtl/array/fp4_pe.sv
sed -n '16,55p' rtl/array/nexus_fp4_top.sv
```

Point to the magnitude table. Code 7 represents +6 and code 15 represents −6. The decoder doubles them to +12 and −12 to remove fractions. Their product is −144. Sixteen such products make −2304. The real dot is −576 after dividing by four. Nine bits hold a product and thirteen hold a block.

Point to `mant`, `shift`, `contribution` and `sums`. A scale is an integer divided by 512. The product of two scales and two doubled payloads gives a denominator of 2²⁰. Only the host applies the final tensor factors and rounds to binary32. Show Eq. (1) in the paper. Two opposite raw sums cancel incorrectly if the block scales differ.

## 1:45–3:00 | Execute the demonstration

```bash
./scripts/judge_demo.sh
```

> The first part runs fresh arithmetic and control tests, lint and generic synthesis. The second part reads the existing routed layouts and verifies their hashes, nine timing corners, LVS evidence, gate-simulation records and energy calculation. The physical flow took much longer than this live check.

Pause at the following output.

- **530 passed** covers the Python model. Each Cocotb suite should show PASS=1 and FAIL=0.
- **49 cycles** at K=16 and **8,209 cycles** at K=4096 agree with the scheduling formula. The longer case uses 256 blocks.
- **16,129 scale pairs** means 127 legal codes times 127. Padding the last tile produces 16,384 comparisons. **4,096 partial sums** checks each PE at every raw beat.
- **315 cells** is the generic standalone MAC count. The physical scaled array has 13,440 standard cells. These counts represent different designs and different synthesis stages.
- Both audits should say **Reported violations: []**. Read the eight reserved sign inputs aloud if asked. The separate generic validator returns 2 because it flags every disconnected input. The boundary audit accepts only the exact eight expected names and zero critical disconnections.

## 3:00–4:15 | Show the physical evidence

```bash
S=results/signoff/baselineeco_20261228T002114Z
sha256sum -c "$S/layout.sha256"
grep Overall "$S/summary.rpt"
tail -3 "$S/lvs.netgen.rpt"
grep -E 'Annotated|^Total|^Clock' "$S"/*.power
grep 'PASS' "$S"/*.sim
```

Show the [final layout](../results/figures/baselineeco_20261228T002114Z.png). For an interactive view on this laptop, run the following in a second terminal from the project directory.

```bash
cd /home/pd/NEXUS-FP4/project
/nix/store/*-devshell-dir/bin/klayout runs/baselineeco_20261228T002114Z/final/gds/nexus_fp4_top.gds
```

> The first scaled route passed timing but had 436 slew checks, 14 capacitance checks and three antenna nets failing. I checked which timing library the repair actually loaded, selected the slow corner, raised repair margins and placed two protection diodes near the affected receivers. The selected route has zero antenna and electrical violations. Magic and KLayout each report zero DRC errors. Netgen matched the circuits uniquely.

## 4:15–5:00 | Explain the result

Show Table VI on page four. Use the same K=16 boundary throughout.

> At 25 MHz, sixteen active MACs give a raw rate of 400 million MACs per second. The scaled design takes one start cycle, sixteen input cycles, sixteen scaling cycles and sixteen output cycles. That is 256 MACs in 49 cycles, or 130.61 million MACs per second. Its estimated power is 3.264 mW, which gives 24.99 pJ per MAC. My main finding is that parallel arithmetic alone does not determine sustained throughput. The schedule and output interface matter.

## Likely questions

**Why 56 bits for four-bit data?** The scale factors span a wide range. The largest absolute integer reduction is 256 × 2304 × 229376², below 2⁵⁵. This protects the exact sum for K up to 4096.

**What is original here?** The implementation combines an exact bounded reduction, shared scale processing, a verified transaction protocol and a reproducible comparison of two routed macro boundaries. E2M1 and NVFP4 are established formats. There is no claim of a vendor-equivalent implementation or priority.

**Why not report maximum frequency?** The SDC constrains 40 ns. Positive slack at that period is evidence for that target. A maximum-frequency claim requires additional characterization.

**Does the scaler alone cost 6.66 times more energy?** No. The scaled macro also stores wide sums, sequences transactions and drains serialized outputs. The two power traces have different input distributions. A matched ablation would be required.

**What remains?** Optimization beyond Phase 4, application-level accuracy benchmarks, a full system with memory and pads, and silicon validation. Possible future experiments include overlapping scaling with input or comparing alternative multipliers. These experiments have not been performed.

## If time is short

Run the one-command demonstration, show Table VI and the final layout, and explain the 49 cycles. If a local dependency fails, use [saved regression output](../results/verification/regression.txt) and the [nine-corner table](../results/signoff/baselineeco_20261228T002114Z/corners.csv). Identify them explicitly as archived results.
