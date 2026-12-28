# Implemented 4×4 baseline

This design computes a tile of C = A × B. Quantize each row of A and column of B in K order. Share one FP32 factor across each complete tensor. Hardware receives one nibble from each row and column per accepted edge. One PE owns each output, so eight nibbles feed sixteen concurrent multiply-adds without inter-PE forwarding.

| Architecture considered | Benefit | Baseline decision |
|---|---|---|
| Parallel, output stationary | Simple alignment, identical coordinates for every K | Chosen for the short 4×4 broadcasts |
| Systolic, output stationary | Shorter neighbor links | Delay alignment and fill/drain control would complicate this first comparison |
| Independently tiled engines | Scalable physical partitioning | Additional buffers and distribution fabric would obscure core cost |

## Clock protocol

A start handshake occurs on start AND idle. The host supplies blocks_minus_one. Reset or clear overrides the transaction. Present sa and sb with the first accepted beat of each aligned 16-term block. Hold in_valid and payload until in_ready. Results remain stable until out_ready. Lanes ascend from least significant bits. Read result only when out_valid. The last handshake completes the transaction. Start again on the next idle cycle.

| Edges, numbered from 1 | K=16 action |
|---|---|
| 1 | Capture block count |
| 2–17 | Accumulate 16 products per PE, selecting zero on beat 0 |
| 18–33 | Apply the scale pair for one row-major PE per edge |
| 34–49 | Transfer 16 signed words in row-major order |

For K=4096, 256 groups share the same output bank. Every additional block adds 32 cycles. At 25 MHz the accepted input rate during compute is 16 MAC/cycle. Across the 49-cycle tile the average is 256/49 MAC/cycle. At 8,209 cycles for 65,536 MACs the average is about 7.98. Both assume no host stalls.

## Scale implementation and hardware boundary

The raw target fp4_mac_array uses external take and first and exposes all 16 signed 13-bit sums in parallel. The scaled nexus_fp4_top integrates controller, PE bank, scale registers, one shared scaler, 16 signed 56-bit sums and output multiplexer. Tensor factors and conversion to binary32 stay external. Do not attribute host energy or memory traffic to this macro.

For nonnegative scale byte (e,f), factor the integer units as m × 2^h. Set m=f and h=0 for e=0. Otherwise m=8+f and h=e−1. Compute signed P × mA × mB in 21 bits (maximum bounded by 2304 × 225 = 518400). Sign extend to 56 bits before shifting by hA+hB. This is mathematically identical to multiplying both 18-bit unit counts. The shared datapath uses ordinary multiplication. Its long path includes selection of partials and old sums, variable shift and final addition.

The input port retains whole E4M3 bytes. Bits 7,15,23,31 of both sa and sb are reserved zero by the nonnegative host contract. Yosys removes these sign-bit loads. Check them in the host, since hardware cannot reject a malformed input. The eight unconnected sign pins explain the connectivity and antenna-model warnings. They are distinct from actual routed antenna ratio failures.

## Mapping

The RTL hierarchy is nexus_fp4_top → array_controller and fp4_mac_array → 16 fp4_pe → one fp4_multiplier_baseline per PE → two fp4_decoder per multiplier. The scaled register bank and arithmetic are in nexus_fp4_top. OpenLane flattened this hierarchy during synthesis. The mapped result has a single design module and its SKY130 cell instances. Inspect the actual cell histogram in the [dashboard](../../results/scaled_baseline.html).
