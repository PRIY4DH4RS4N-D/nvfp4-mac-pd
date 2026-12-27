"""Payload codes and one-round binary32 conversion."""
import math
from fractions import Fraction as F

Q = (0, 1, 2, 3, 4, 6, 8, 12)


def q(code):
    if type(code) is not int or not 0 <= code < 16:
        raise ValueError(code)
    return (-1 if code & 8 else 1) * Q[code & 7]


def decode(code):
    return -0.0 if code == 8 else q(code) / 2


def nearest(x, levels):
    return min(range(len(levels)), key=lambda i: (abs(x-levels[i]), i % 2))


def encode(x):
    if not math.isfinite(x):
        raise ValueError(x)
    return (8 if math.copysign(1, x) < 0 else 0) | nearest(abs(F(x))*2, Q)


def binary32(x):
    """Round exact ratio to a 24-bit significand with subnormal spacing."""
    a = abs(F(x))
    if not a:
        return math.copysign(0., x)
    e = a.numerator.bit_length() - a.denominator.bit_length()
    if a < F(2)**e:
        e -= 1
    step = F(2)**max(-149, e-23)
    y = round(a/step)*step
    return math.copysign(math.inf if y >= 2**128 else float(y), x)
