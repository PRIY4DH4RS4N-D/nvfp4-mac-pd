# Bounds
For L products, require 2^(W-1) ≥ 144L+1, giving W = 1 + ceil(log2(144L+1)). Sixteen terms reach 2304 quarter units and need 13 bits. At 4096 terms a uniform-scale sum needs 21. With varying scales use the scaled bound in [the contract](../PROJECT_SPECIFICATION.md).
