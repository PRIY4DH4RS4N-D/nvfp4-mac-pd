from .fp4_format import nearest


def units(code):
    if type(code) is not int or not 0 <= code <= 126:
        raise ValueError(code)
    e, f = divmod(code, 8)
    return (8+f) << (e-1) if e else f


LEVELS = tuple(map(units, range(127)))


def scale_code(x):
    if x < 0:
        raise ValueError(x)
    return max(int(x > 0), nearest(x*512, LEVELS))
