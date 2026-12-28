# Phase 4 layout handoff

The local archive `layouts/NEXUS-FP4-phase4.zip` contains both GDSII files, final DEF and logical netlists, nominal SPEFs, run configurations, activity and timing reports, layouts rendered by KLayout, regression output and checksums. Generated binaries stay outside Git. The archived run files retain project-relative paths. Verify from the unpacked archive root with `sha256sum -c SHA256SUMS`.

| SKY130A HD at 25 MHz | [Raw array](RAW_ARRAY.md) | [Block-scaled array](SCALED_REPAIR.md) |
|---|---:|---:|
| Selected route | raweco_20261228T001525Z | baselineeco_20261228T002114Z |
| Top | fp4_mac_array | nexus_fp4_top |
| Die / core area (µm²) | 117,206 / 105,416 | 263,330 / 245,708 |
| Standard cells (µm²) | 35,410.2 | 102,216 |
| Setup / hold worst slack (ns) | +21.2535 / +0.0564 | +13.9725 / +0.0627 |
| Nominal VCD power (mW) | 1.501795 | 3.264190 |
| Cycles per K=16 tile | 16 | 49 |
| MMAC/s | 400.000 | 130.612 |
| pJ/MAC | 3.7545 | 24.9915 |

Both final layouts have zero antenna, routing, Magic, KLayout, XOR, electrical, critical connectivity and LVS violations in the archived reports. Both passed nine-corner timing. The scaled layout intentionally leaves eight host-validated scale sign bits unloaded. The generic validator flags those ports and exits 2. The pin-specific audit checks all eight names and rejects any other disconnected pin. See the [verification sweep](../verification/ARRAY_COVERAGE.md) and [gate replay](../verification/ARRAY.md).

The raw design continuously accepts a beat per cycle. The scaled design includes start, 16 compute cycles, 16 serialized scale updates and 16 output transfers. These workloads and interfaces differ, so subtracting the power figures cannot isolate the scaler. Power uses functional gate activity and nominal extracted parasitics at TT, 25 °C and 1.8 V. The estimates exclude the external tensor finish and system overhead. Frequency is the verified SDC target. No maximum frequency sweep or foundry signoff is claimed.

## Rebuild the archive

Run from the project directory with the original run folders and build records present. Supply a fresh output filename.

```bash
.venv/bin/python automation/package_layouts.py \
    results/processed/raweco_20261228T001525Z.json \
    results/processed/baselineeco_20261228T002114Z.json \
    layouts/phase4-review.zip
```

The packager checks both designs against the live run and archived records, then reads back the ZIP to check its integrity. The original archive SHA-256 is `c3bd04fe883058bb40fda162499d51b4a02afd3306114fb8efab17842b3e3f1c`. ZIP timestamps can change when repackaged.
