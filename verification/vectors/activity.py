"""Generate 8 K=16 tiles and expected raw output words for gate simulation."""
from random import Random
from verification.golden.matrix_reference import tile


def pack(values,width):
    return sum(x<<(width*i) for i,x in enumerate(values))


rng=Random(419)
for _ in range(8):
    a,b=[[([rng.randrange(16) for _ in range(16)],[rng.randrange(1,127)])
          for _ in range(4)] for _ in range(2)]
    answers=sum(tile(a,b),[])
    for k,r in enumerate(answers):
        inputs=[pack([row[0][k] for row in mat],4) for mat in (a,b)]
        scales=[pack([row[1][0] for row in mat],8) for mat in (a,b)]
        print(f'{inputs[0]:04x}{inputs[1]:04x}{scales[0]:08x}{scales[1]:08x}{r%(1<<56):014x}')
