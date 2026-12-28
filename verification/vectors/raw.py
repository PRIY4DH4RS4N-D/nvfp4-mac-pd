"""Pack two four-lane inputs and sixteen signed partial sums per beat."""
from random import Random
from verification.golden.fp4_format import q


def pack(values, width):
    return sum((v % (1 << width)) << (i * width) for i, v in enumerate(values))


def generate():
    rng = Random(420)
    for block in range(16):
        sums = [0] * 16
        for _ in range(16):
            a, b = [[rng.randrange(16) for _ in range(4)] for _ in range(2)]
            if block < 2:
                a, b = [7] * 4, [7 + 8 * block] * 4
            for i in range(16):
                sums[i] += q(a[i // 4]) * q(b[i % 4])
            print(f'{pack(a,4):04x}{pack(b,4):04x}{pack(sums,13):052x}')


if __name__ == '__main__':
    generate()
