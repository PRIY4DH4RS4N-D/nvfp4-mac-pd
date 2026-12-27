import json
from pathlib import Path
from verification.golden.fp4_format import decode
from verification.golden.fp4_multiply import product
from verification.golden.block_scaling import units

vectors=[]
for a in range(16):
    acc=0
    for b in range(16):
        p=product(a,b)
        acc+=p
        vectors.append(dict(id=16*a+b,a=a,b=b,x=decode(a),y=decode(b),p=p,acc=acc,
                            sa=56,sb=60,scaled_prefix=acc*units(56)*units(60)))
Path(__file__).with_name('pairs.json').write_text(json.dumps(vectors,indent=1)+'\n')
