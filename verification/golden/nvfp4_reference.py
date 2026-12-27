from fractions import Fraction as F
import math
from .fp4_format import binary32
from .fp4_mac import block
from .block_scaling import units


def scaled(a, b):
    x, sa = a
    y, sb = b
    if not (1 <= len(sa) == len(sb) <= 256 and len(x) == len(y) == 16*len(sa)):
        raise ValueError("misaligned blocks")
    return sum(block(x[k:k+16], y[k:k+16])*units(sa[k//16])*units(sb[k//16])
               for k in range(0, len(x), 16))


def finish(r, ta, tb):
    if any(not math.isfinite(t) or t <= 0 or binary32(t) != t for t in (ta,tb)):
        raise ValueError("expected positive binary32 scales")
    return binary32(F(r, 2**20)*F(ta)*F(tb))
