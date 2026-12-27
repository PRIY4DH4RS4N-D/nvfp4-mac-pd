from fractions import Fraction as F
import math
from .fp4_format import binary32, encode, decode
from .block_scaling import scale_code, units


def quantize(rows):
    """K-contiguous rows of A or B transpose, sharing one tensor factor."""
    if not rows or not 0 < len(rows[0]) <= 4096 or len(rows[0]) % 16:
        raise ValueError("pad K to blocks of 16")
    if any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("ragged tensor")
    rows = [[binary32(x) for x in row] for row in rows]
    peak = max(abs(x) for row in rows for x in row)
    t = max(2**-149, binary32(F(peak)/2688)) if peak else 1.
    result = []
    for row in rows:
        codes, scales = [], []
        for k in range(0, len(row), 16):
            xs = row[k:k+16]
            s = scale_code(F(max(map(abs, xs)))/(6*F(t)))
            scales.append(s)
            step = F(t)*units(s)/512
            codes.extend(encode(F(x)/step if x else x) for x in xs)
        result.append((codes, scales))
    return result, t


def dequantize(row, t):
    codes, scales = row
    if len(codes) != 16*len(scales) or not math.isfinite(t) or t <= 0:
        raise ValueError("invalid tensor")
    return [F(decode(c))*units(scales[i//16])*F(t)/512 for i,c in enumerate(codes)]
