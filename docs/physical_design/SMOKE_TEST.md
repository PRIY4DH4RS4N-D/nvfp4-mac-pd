# Counter implementation and inspection record

Initial generic test. Icarus passed 262 checks. Generic Yosys synthesis produced 24 cells including 8 enabled synchronous-reset flops and 16 combinational cells. See subsequent implementation below. The synchronous active-high reset takes precedence over enable. Increment wraps from 255 to zero. Test stimulus changes on falling edges and samples one nanosecond after rising edges to avoid register update races.

The candidate [configuration](../../environment/smoke/config.json) uses [OpenLane design file syntax](https://openlane2.readthedocs.io/en/stable/reference/configuration.html). Start at 20 ns (50 MHz target), with a provisional 150 × 150 µm die to leave room for power straps on a tiny design. Verify configuration against the installed release. This floorplan is unsuitable for estimating accelerator density.

| Stage and purpose | Inputs and controls | Inspect outputs and diagnose |
|---|---|---|
| Simulation checks behavior | counter.v, tb_counter.sv, Icarus SystemVerilog mode | Compile log, vvp output. Check reset priority, stalls, wrap and recovery. Stop on X or mismatch. |
| Synthesis maps logic | RTL, Liberty, top and clock | Yosys netlist, cell histogram, warnings. Check eight state bits, unexpected latches or optimized outputs. |
| Floorplan establishes placement rows | Netlist, tech and cell LEF, die bounds, margins | DEF/ODB, pin locations and utilization. Check blocked pins or insufficient rows. |
| PDN connects supply rails | Floorplan, supply names, strap pitch and offsets | Inspect straps and vias in database and connectivity log. A small core may lack room for a stripe pair. |
| Placement assigns legal sites | Powered database, density, timing constraints | Placement database, violations, congestion and estimated wirelength. Investigate overlap and excessive density. |
| CTS distributes clock | Placed flops, clock port, buffers and slew limits | Clock buffers, skew and insertion delay. Confirm sinks. An ideal clock lacks the routed tree delays used for propagated-clock checks. |
| Global routing allocates tracks | CTS database, routing layers and capacities | Guides and overflow reports. Investigate blocked channels. |
| Detailed routing builds wires | Guides, design rules, via choices | Routed DEF/ODB, shorts, opens, antenna and routing violations. |
| Extraction and STA assess delay | Routed wires, RC corner, Liberty and SDC | SPEF, setup and hold slack, TNS and unconstrained endpoints. Check clock and I/O assumptions before interpreting slack. |
| Stream-out creates layout | Routed geometry, layer map and cell GDS | Check nonempty GDSII, open in KLayout and inspect top, pins, rails and missing references. |
| DRC and LVS check geometry and connectivity | Layout, PDK decks, extracted and reference netlists | Record Magic/KLayout violations and Netgen comparison where supported. Distinguish skipped checks from zero violations. |

Retain resolved configuration, logs, final metrics, constraints, corner names, tool versions, report paths and layout. A successful stream-out alone cannot establish signoff.

## Verified run RUN_2026-12-27_13-19-59

Under environment/smoke/runs, inspect final/metrics.json, 54-openroad-stapostpnr/summary.rpt and 68-netgen-lvs/reports/lvs.netgen.rpt. At 20 ns overall setup/hold slack +13.7095/+0.1250 ns, both TNS zero across nine corners. Register-only setup summary N/A. Standard-cell area 785.754 µm². Routing, Magic and KLayout DRC counts zero. Antenna nets and LVS errors zero. Netgen uniquely matched 56 devices and 53 nets. KLayout batch read final/gds/counter.gds with top counter and 25 cell definitions.

All 441 TIMESCALEMOD warnings in 01-verilator-lint target one generated .bb.v. Omit design timescale in delay-free array RTL and set it in the testbench. Generic SDC used. Pre-route estimates lack routes. LEF58 enclosure interpretation limited, no long-wire threshold or explicit IR sources. EQY skipped. No fabrication claim.
