from .nvfp4_reference import scaled, finish
from .fp4_quantize import quantize


def tile(a, bt):
    return [[scaled(row, col) for col in bt] for row in a]


def matmul(a, b):
    if not b or not b[0] or any(len(r) != len(b[0]) for r in b):
        raise ValueError("invalid B")
    x, ta = quantize(a)
    y, tb = quantize(list(zip(*b)))
    return [[finish(r, ta, tb) for r in row] for row in tile(x, y)]
