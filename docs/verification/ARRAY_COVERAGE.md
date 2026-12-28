# Array verification

Use the existing OpenLane development shell with the project verification venv present. Run from the Git root.

```bash
for m in 1 2 4; do
    for n in 1 2 4; do
        scripts/test_rtl.sh "$m" "$n" || exit 1
    done
done
scripts/test_scales.sh
scripts/raw_test.sh
```

All nine shapes passed. The three existing square runs are in build/test{1,2,4}.log. The six additional rectangular runs are in build/rect-MxN.log. Each seed-418 test checks 14 transactions against the matrix model, including zeros, identity, cancellation, stalls, controller aborts, and K=4096. The 4×4 no-stall measurements were 49 cycles at K=16 and 8,209 at K=4096. The 56-bit result is scaled by 2⁻²⁰ before external tensor factors.

The scale sweep uses 1,024 tiles of 16 outputs, covering all 127² legal ordered scale pairs with edge padding. Alternating rows produce +2304 or −2304 raw sums. The sweep checks the registered scaled outputs with the host integer model. Each pair is tested at one sign, with edge repeats. The first testbench held constant operands from declaration and returned unknowns on tile 0 in Icarus. Driving the input changes after reset triggered combinational evaluation and all 16,384 results passed. No RTL change was needed.

The raw test compares all 16 partial sums after every beat for 16 consecutive blocks (4,096 values), with directed extrema then random data from seed 420. Hold and clear are checked separately. Supply a completed raw OpenLane run directory as the argument to scripts/raw_test.sh for functional cell simulation and nominal SPEF power estimation. The raw port exposes 208 bits in parallel and needs a downstream capture every 16 cycles. The scaled port drains one word per cycle. Their sustained rates and test stimuli differ.
