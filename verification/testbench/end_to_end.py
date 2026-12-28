"""Run two-block binary32 matrices through the real 4x4 RTL and host finish."""
import random
from fractions import Fraction
import struct
import cocotb
from cocotb.triggers import Timer
from verification.golden.fp4_quantize import quantize, dequantize
from verification.golden.nvfp4_reference import finish
from verification.testbench.test_array import pack


@cocotb.test()
async def host_round_trip(d):
    rng=random.Random(421)
    async def tick():
        d.clk.value=0
        await Timer(20,'ns')
        d.clk.value=1
        await Timer(20,'ns')

    d.reset.value=1
    d.start.value=d.in_valid.value=d.clear.value=0
    d.out_ready.value=1
    d.blocks_minus_one.value=1
    await tick()
    d.reset.value=0
    for case in range(6):
        def make():
            return [[rng.randrange(-127,128)*2.**(case-5 + (k//16)*3)
                     for k in range(32)] for _ in range(4)]
        x,y=make(),make()
        if case==0:
            x[1]=[0.]*32
        if case==1:
            y=[row[:16]+row[:16] for row in y]
            x=[row[:16]+[-v for v in row[:16]] for row in x]
        a,ta=quantize(x)
        b,tb=quantize(y)
        d.start.value=1
        await tick()
        d.start.value=0
        for k in range(32):
            d.in_valid.value=1
            assert d.in_ready.value
            for lanes,operand,scale in ((a,d.a,d.sa),(b,d.b,d.sb)):
                operand.value=pack([q[k] for q,_ in lanes],4)
                scale.value=pack([s[k//16] for _,s in lanes],8)
            await tick()
            if k%16==15:
                d.in_valid.value=0
                for _ in range(16):
                    assert not d.in_ready.value and not d.out_valid.value
                    await tick()
        for idx in range(16):
            assert d.out_valid.value and d.index.value==idx
            i,j=divmod(idx,4)
            lhs,rhs=dequantize(a[i],ta),dequantize(b[j],tb)
            exact=sum(u*v for u,v in zip(lhs,rhs))
            r=d.result.value.signed_integer
            assert Fraction(r,1<<20)*Fraction(ta)*Fraction(tb)==exact
            assert finish(r,ta,tb)==struct.unpack('f',struct.pack('f',float(exact)))[0]
            await tick()
        assert d.idle.value
    d._log.info("96 scaled RTL entries matched exact dequantized dots and FP32 outputs")
