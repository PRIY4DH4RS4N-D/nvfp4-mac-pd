# Phase 3 evidence

Run scripts/test_rtl.sh in the Nix environment. Cocotb 1.9.2 and Icarus 12 checked decoder and multiplier hierarchy, accumulator flags and MAC on 1,343 edges (seed 417). All 16 codes and 256 ordered pairs passed. Both signs exceeded the normal 16-term contract in deliberate wrap tests. Random gaps, consecutive operations, reset and clear passed. The testbench uses a scoped host library directory for Python's expat and ffi dependencies because the Nix loader lacked them. Adding all Ubuntu libraries caused incompatible libc resolution and was discarded.

From build/mac/trace.vcd (picoseconds converted to ns):

    edge ns         5    15    25
    reset           1     0     0
    valid           1     1     1
    a,b           0,0   0,0   0,1
    sum after       0     0     0
    out_valid       0     1     1

Combinational decoding and signed product feed a single rising-edge register update. One pair per cycle, 16 valid pairs per legal block. W ≥ 9. Reset or clear discards the input. Verilator --lint-only -Wall passed. Yosys read_verilog -sv, hierarchy -check, synth -top fp4_mac_baseline, check -assert and stat produced 315 generic cells (13 enabled sum bits, two flags and 300 logic cells). ABC mapped multiplication to gates, no latch or residual multiplier. No technology area inferred here. Logs under build/mac. Yosys SAT after prep -flatten and memory_map proved p=0 for a=8 with arbitrary b and b=0 with arbitrary a. No full sequential proof.
