import math
import random
import pytest
import struct
from verification.golden.fp4_format import decode, encode, binary32
from verification.golden.fp4_multiply import product
from verification.golden.fp4_mac import mac
from verification.golden.block_scaling import units, scale_code
from verification.golden.fp4_quantize import quantize, dequantize
from verification.golden.matrix_reference import matmul
from verification.golden.nvfp4_reference import scaled, finish


def value(c):
    e, m = divmod(c % 8, 2)
    return (-1 if c >= 8 else 1)*(2**(e-1)*(1+m/2) if e else m/2)


@pytest.mark.parametrize("c", range(16))
def test_payload(c):
    assert decode(c) == value(c) and encode(decode(c)) == c


@pytest.mark.parametrize("i", range(256))
def test_pair(i):
    a,b = divmod(i,16)
    assert product(a,b) == 4*value(a)*value(b)


def factor(s):
    e,m = divmod(s,8)
    return 2**(e-7)*(1+m/8) if e else m*2**-9


@pytest.mark.parametrize("s", range(256))
def test_scale(s):
    if s > 126:
        with pytest.raises(ValueError):
            units(s)
    else:
        assert units(s)/512 == factor(s) and scale_code(factor(s)) == s


def test_limits():
    for c,sign in [(7,1),(15,-1)]:
        a,b = [7]*4096,[c]*4096
        assert mac(a,b) == sign*589824
        assert scaled((a,[126]*256),(b,[126]*256)) == sign*31032616182349824
    assert mac([7]*16,[7,15]*8)==0
    assert encode(5)==6 and encode(.75)==2 and encode(-99)==15
    assert binary32(2**-150)==0 and finish(2**20,2**100,2**100)==math.inf
    assert quantize([[-0.]*16])==([([8]*16,[0])],1.)
    assert scale_code(2**-12)==1
    for call in [lambda: decode(16), lambda: encode(math.nan),lambda: quantize([[1]]),
                 lambda: finish(0,0,1), lambda: scaled(([1],[]),([1],[]))]:
        with pytest.raises(ValueError):
            call()


def test_random():
    rng=random.Random(416)
    for _ in range(100):
        x,y=[[rng.randrange(16) for _ in range(64)] for _ in range(2)]
        u,v=[[rng.randrange(127) for _ in range(4)] for _ in range(2)]
        expected=sum(value(a)*factor(u[i//16])*value(b)*factor(v[i//16])
                     for i,(a,b) in enumerate(zip(x,y)))
        assert scaled((x,u),(y,v))==expected*2**20
    a=[[rng.uniform(-9,9) for _ in range(32)]]
    b=[[rng.uniform(-5,5)] for _ in range(32)]
    x,t=quantize(a)
    y,w=quantize(list(zip(*b)))
    dot=sum(i*j for i,j in zip(dequantize(x[0],t),dequantize(y[0],w)))
    assert matmul(a,b)==[[struct.unpack('f',struct.pack('f',dot))[0]]]
