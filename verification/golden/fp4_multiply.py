from .fp4_format import q


def product(a, b):
    """Signed integer in quarter units."""
    return q(a)*q(b)
