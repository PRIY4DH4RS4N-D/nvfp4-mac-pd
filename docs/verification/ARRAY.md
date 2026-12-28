
## Full host and hardware round trip

Run `ARRAY_TEST=verification.testbench.end_to_end scripts/test_rtl.sh 4 4`. Six 4×32 by 32×4 transactions (seed 421) start with exactly representable binary32 inputs and include a zero row, cancellation and unequal block magnitudes. Each of the 96 output entries passed two comparisons. The scaled integer multiplied by both tensor factors and 2⁻²⁰ matched a rational dot of dequantized elements exactly. The host finish matched binary32 packing of the same dot. Input quantization and final rounding run on the host.

## Post-route replay

Run `scripts/routed_power.sh runs/<scaled-run>`. Eight seeded tiles (419) exercise K=16, uninterrupted transactions at 40 ns and 128 result words. The extracted netlist changes port ordering, so the testbench connects by name. Zero-delay SKY130 functional simulation checks data and valid sequencing. No SDF timing claim is made. The VCD records two hierarchy levels, including cell pins. The initial one-level dump annotated only 174 ports. The corrected original-route trace annotated 31,787 pins. OpenSTA reads the nominal SPEF and TT Liberty at 1.80 V, 25 °C. Tap, decap and some fill cell models are black boxes in this power analysis. Power excludes the host, memory system and pad ring.
