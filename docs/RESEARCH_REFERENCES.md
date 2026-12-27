# Research notes and source register

Reviewed 2026-12-27. Release-specific behavior can differ. These references establish numeric conventions only.

1. [NVIDIA Transformer Engine 2.16, NVFP4](https://docs.nvidia.com/deeplearning/transformer-engine-releases/release-2.16/user-guide/features/low_precision_training/nvfp4/nvfp4.html) describes reconstructed values as E2M1 times a local E4M3 factor times a global FP32 factor. The 1D recipe groups 16 values. Training options such as 2D scaling and stochastic rounding are outside this baseline.
2. [OCP MX specification, sections 5.3 and 5.4](https://www.opencompute.org/documents/ocp-microxcaling-mx-specification-v1-1-0/) supplies the element equations, E2M1 extrema and E4M3 exceptional codes. MX defines a separate block format. Its scale policy does not define NVFP4.
3. [NVIDIA TensorRT quantization schemes](https://docs.nvidia.com/deeplearning/tensorrt/latest/inference-library/quantized-types-schemes.html) describes FP4 nearest-even conversion, clipping and global dequantization of block scales. A quantization multiplier can be the reciprocal of a stored reconstruction factor. This project stores reconstruction factors throughout.

| Representation | Significant bits for normal values including leading bit | Scaling and precision |
|---|---:|---|
| NVFP4 | 2 | 16 E2M1 elements share one E4M3 byte plus FP32 per tensor. 4.5 bits/element plus tensor metadata before padding. |
| MXFP4 | 2 | 32 E2M1 elements share one E8M0 power of two. 4.25 bits/element before padding. |
| FP8 E4M3 | 4 | 8 bits per scalar, maximum 448. External scaling depends on recipe. E5M2 trades precision for range. |
| IEEE binary16 | 11 | 16 bits per scalar, 5 exponent bits, maximum 65504, no required block metadata. |

Shorter groups reduce the number of neighbors exposed to a large outlier. A fractional scale can fit the local range more closely than a power of two. Neither removes the spacing between E2M1 codes. For example, 5 is midway between 4 and 6 and rounds to 4 with ties to even. Relative error can reach 100% for small inputs rounded to zero.

An element format alone does not select a reduction order, accumulator width, cycle schedule or hardware topology. All such choices below are project decisions. No inference about internal Blackwell circuits or bitwise vendor GEMM equivalence is intended.
