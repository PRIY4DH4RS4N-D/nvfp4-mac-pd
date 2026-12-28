"""Cover every legal pair of unsigned E4M3FN scales in 4x4 tiles."""
from verification.golden.block_scaling import units
from verification.vectors.raw import pack

for row in range(0, 127, 4):
    for col in range(0, 127, 4):
        a, b = [[min(126, start+i) for i in range(4)] for start in (row, col)]
        print(f'{pack(a,8):08x}{pack(b,8):08x}', end='')
        sums = [(-2304 if i%2 else 2304)*units(x)*units(y)
                for i,x in enumerate(a) for y in b]
        print(f'{pack(sums,56):0224x}')
