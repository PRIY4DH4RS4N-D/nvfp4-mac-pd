# Baseline design contract v0.1

Proposed independently for verification and implementation. Public format provenance is in [research notes](RESEARCH_REFERENCES.md). Cycle counts are design targets.

## Payload and quantizer

Bits [3:0] are s ee m, bias 1. Apply sign (-1)^s to m/2 for e=0 and to 2^(e−1) × (1+m/2) otherwise. Exponent 3 is finite. There are no infinity or NaN codes.

| Low three bits | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Magnitude | 0 | 0.5 | 1 | 1.5 | 2 | 3 | 4 | 6 |
| Twice magnitude | 0 | 1 | 2 | 3 | 4 | 6 | 8 | 12 |

0x0 and 0x8 are signed zeros. Preserve sign in scalar conversion, including underflow. Both decode to integer zero. 0.5 is subnormal. Use nearest representable with ties to even retained LSB and clamp finite magnitude to the destination maximum for payload and block scale.

Project recipe for each finite binary32 operand tensor independently, using exact ratios between stated rounding points:

1. Store T = binary32(max absolute input / 2688), with 2688 = 448 × 6. Use nearest even with gradual underflow. For an all-zero tensor use T=1. If positive T rounds to zero use 2^-149.
2. Along K take aligned groups of 16. Store S = E4M3FN(block absolute maximum / (6 T)). Use nonnegative sign-zero bytes 0x00 through 0x7e. Bias 7, subnormal step 2^-9, maximum 448, no infinities. Reject 0x7f and all sign-one bytes including negative zero. If a nonzero block scale rounds to zero promote to 0x01. An all-zero block uses S=0 and signed zero payloads.
3. Encode x/(T S) to E2M1 using the stored scales, bypassing division for zero blocks. Reconstruct as d × S × T with d the decoded value. Reject nonfinite source data and nonpositive or nonfinite external T. Host validates metadata before launch. A hardware zero factor nulls the block contribution regardless of payload.

## Exact reduction

Decode q=2d into signed 5-bit two's complement. Signed multiplication gives p=qA × qB in [-144,144], requiring 9 bits. Both extrema occur with magnitudes 6 and equal or opposite signs. Retain the full intermediate before narrowing with a sign-extension check. Physical value is p/4.

For L positive terms, 2^(W−1)−1 must cover 144L, so W=1+ceil(log2(144L+1)). At L=16, raw P=sum(p) reaches ±2304, requiring 13 bits. The true block dot is P/4, at most 576 in magnitude. For L=4096 a uniform-scale raw sum needs 21 bits. Never use that shortcut across unequal scale products.

Represent S as u × 2^-9. With exponent e and fraction f, u=f for e=0 and (8+f) shifted left by e−1 otherwise. Thus 0 ≤ u ≤ 229376 fits unsigned 18 bits. Zero-extend before signed multiplication. For each output:

    B = K / 16
    R = sum over b of P[b] × uA[b] × uB[b]
    C = roundBinary32(R × 2^-20 × TA × TB)

The 20 fractional bits account for two payload and eighteen scale bits. Bound one contribution by 2304 × 229376² = 121221156962304 (48 signed bits). Choose B ≤ 256, giving |R| ≤ 31032616182349824 (56 signed bits). Accumulate at full precision. No legal integer overflow or saturation. Standalone accumulator wraps modulo 2^W on out-of-contract overflow and flags signed overflow on that update. Controller prevents excess terms. Host multiplies exact dyadic values then rounds once to binary32 nearest even, gradual underflow, signed infinity on overflow and +0 for exact cancellation.

Example with T values of 1 and raw block sums +4 and −4, scale pairs (2,1) and (1,1) yield 2−1=1. Adding raw blocks first gives zero. Exact reduction preserves the quantized dot, not the original inputs.

## Interfaces and schedule

Development order is combinational decoder, combinational conventional multiplier, registered MAC, 16-term block dot, shared scaler, then parameterized array. One rising-edge clock. Synchronous active-high reset dominates clear, which dominates updates. Either discards partial work, clears sums, counters, flags and pending output validity. No handshake on those edges. Standalone MAC accepts one valid pair per cycle, holds on gaps, and exposes the updated sum immediately after the accepting edge with registered valid for that update. Clear separately before a new standalone sequence. Integrated block starts select zero as the addend on the first accepted beat.

- One tile A[M,K] × B[K,N] per transaction. M,N elaboration parameters initially 1, 2 or 4, square configurations first. K=16..4096 in steps of 16. Host pads tails with zeros and tiles larger matrices. No bias or initial C. Lanes ascend from least significant bits.
- Idle accepts start with an 8-bit blocks-minus-one field. Stream begins next cycle. Each in_valid AND in_ready edge broadcasts M four-bit A[i,k] across rows and N four-bit B[k,j] down columns. One common handshake. Hold data stable while stalled. Capture M+N scale bytes on the first accepted beat of each block. Host retains both tensor factors against the transaction.
- Each PE owns one output. Invalid input leaves the reduction index and sums unchanged. After the 16th accepted edge freeze P, lower input ready and process one PE per cycle in row-major order through a single combinational scale datapath into its own registered R. No overlap. First block overwrites R, later blocks add. Resume input after MN updates or enter drain after the last block.
- Drain signed 56-bit R with row-major index and last flag. Hold out_valid and payload until out_ready. Return idle after the last transfer. No simultaneous restart. Raw diagnostic block results are signed 13-bit quarter units, separate from the scaled interface.
- With no stalls, counting start as cycle 1, first output transfer is cycle 2+B(16+MN). Total cycles through last transfer = 1+B(16+MN)+MN. A 4×4 single block takes 49 cycles for 256 MACs. Active compute rate is 16 MACs/cycle, transaction average 256/49. For many blocks the average approaches 8. Verify against simulations before reporting throughput. Extra scaler pipeline stages require an explicit contract revision.

Phase 4 targets separate raw and block-scaled builds. Quantization and final tensor scaling remain external. Label every run by hardware boundary. Defer clock choice to mapped timing. No implied frequency, power or physical closure.
