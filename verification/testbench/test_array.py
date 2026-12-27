import random
import cocotb
from cocotb.triggers import Timer
from verification.golden.matrix_reference import tile


def pack(xs,width):
    return sum(x<<(i*width) for i,x in enumerate(xs))


@cocotb.test()
async def array(d):
    rng=random.Random(418)
    m,n=len(d.a)//4,len(d.b)//4

    async def edge():
        d.clk.value=0
        await Timer(5,'ns')
        d.clk.value=1
        await Timer(5,'ns')

    for pin in ('clear','start','in_valid','out_ready','a','b','sa','sb','blocks_minus_one'):
        getattr(d,pin).value=0
    d.reset.value=1
    await edge()
    d.reset.value=0
    for pin in (d.reset,d.clear):
        d.start.value=1
        await edge()
        d.start.value=0
        d.in_valid.value=1
        await edge()
        pin.value=1
        await edge()
        pin.value=0
        await Timer(1,'ns')
        assert d.idle.value
    for case in range(14):
        blocks = 256 if case==13 else (1 if case<4 else 2)
        def row(i):
            codes=[rng.randrange(16) for _ in range(16*blocks)]
            scales=[rng.randrange(127) for _ in range(blocks)]
            if case==0:
                codes=[0]*16
            if case==1:
                codes=[2*int(k==i) for k in range(16)]
                scales=[56]
            if case in (2,13):
                codes=[7]*len(codes)
                scales=[126]*blocks
            if case==4:
                codes=[15,7]*16
                scales=[1,126]
            return codes,scales
        a,b=[row(i) for i in range(m)],[row(i) for i in range(n)]
        if case==4:
            b=[([7]*32,[126,0]) for _ in b]
        expected=sum(tile(a,b),[])
        d.start.value=1
        d.blocks_minus_one.value=blocks-1
        await edge()
        cycles=1
        d.start.value=0
        stalls=0
        for block in range(blocks):
            for k in range(16):
                assert d.in_ready.value and not d.out_valid.value
                d.a.value=pack([x[0][block*16+k] for x in a],4)
                d.b.value=pack([x[0][block*16+k] for x in b],4)
                d.sa.value=pack([x[1][block] for x in a],8) if not k else 0
                d.sb.value=pack([x[1][block] for x in b],8) if not k else 0
                if case==5 and k%3==0:
                    d.in_valid.value=0
                    await edge()
                    stalls+=1
                d.in_valid.value=1
                await edge()
                cycles+=1
            for _ in range(m*n):
                assert not d.in_ready.value and not d.out_valid.value
                await edge()
                cycles+=1
        for i,value in enumerate(expected):
            for ready in ([0,1] if case==5 else [1]):
                assert d.out_valid.value and int(d.index.value)==i
                assert d.result.value.signed_integer==value,(case,i,value,d.result.value)
                assert d.last.value==(i==m*n-1)
                d.out_ready.value=ready
                await edge()
                stalls+=1-ready
                cycles+=ready
        assert d.idle.value and cycles==1+blocks*(16+m*n)+m*n
        d._log.info("case=%d blocks=%d cycles=%d stalls=%d",case,blocks,cycles+stalls,stalls)
