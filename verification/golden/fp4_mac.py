from .fp4_multiply import product


def mac(a, b):
    if len(a) != len(b) or not 1 <= len(a) <= 4096:
        raise ValueError("invalid reduction length")
    return sum(map(product, a, b))


def block(a, b):
    if len(a) != 16:
        raise ValueError("expected 16 terms")
    return mac(a, b)
