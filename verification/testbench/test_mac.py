import random
import cocotb
from cocotb.triggers import Timer
from verification.golden.fp4_multiply import product
from verification.golden.fp4_format import q


@cocotb.test()
async def arithmetic(d):
    rng = random.Random(417)
    acc = 0
    cases = [(0,0,1,0,1)] + [(a,b,0,0,1) for a in range(16) for b in range(16)]
    for a in (7,15):
        cases += [(0,0,0,1,1)] + [(a,7,0,0,1)]*30
    cases += [(rng.randrange(16),rng.randrange(16),i%101==0,i%47==0,i%5!=0)
              for i in range(1024)]
    for a,b,r,c,v in cases:
        d.clk.value=0
        d.a.value=a
        d.b.value=b
        d.reset.value=int(r)
        d.clear.value=int(c)
        d.valid.value=int(v)
        await Timer(5,'ns')
        assert d.mult.x.value.signed_integer==q(a)
        assert d.mult.y.value.signed_integer==q(b)
        assert d.p.value.signed_integer==product(a,b)
        raw=0 if r or c else acc+v*product(a,b)
        acc=(raw+4096)%8192-4096
        d.clk.value=1
        await Timer(5,'ns')
        assert d.sum.value.signed_integer==acc
        assert d.overflow.value==(raw!=acc)
        assert d.out_valid.value==(v and not (r or c))
    d._log.info("Checked %d edges",len(cases))
