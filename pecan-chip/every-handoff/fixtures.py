"""Clocked comparisons. The selector lives only in the test fixture."""
from codebook import *
from random import Random

def orders(ids):
    a,b=map(lambda s:pack(encode(s),5),(A,B))
    assert (a,b)==tuple(ids[3:5])
    yield a,b,0,-1,0,-1
    for x in ids[:170]:
        yield x,b,0,-1,0,-1
    # Extreme choices, short runs and both starters.
    for i in range(26):
        for m in (0,0x1ffffff):
            yield a,b,((1<<i)-1)^m,-1,0,-1
    yield a,b,0xaaaaaa,-1,0,-1
    yield a,b,0x1555555,-1,0,-1
    yield a,b,sum(1<<i for i in (6,13)),-1,0,-1
    yield a,b,sum(1<<i for i in range(25) if sum(j<=i for j in (3,7,13,20,23))%2),-1,0,-1
    # A 24-sample false prefix. Either final choice must close the door.
    x,y=wire(ROWAN),wire(ALDER)
    for i in [24,25]:
        yield x,y,(1<<i)-(1<<12),-1,0,-1
    # Every single bus error, reset on every possible tick, a clean return.
    for i in range(33):
        for bit in range(8):
            yield a,b,0,i,1<<bit,-1
        yield a,b,0,-1,0,i
        yield a,b,0,-1,0,-1
    # Negative control. Route the high wire separately at the last mark.
    # Deliver actual bus values, no selector sideband. Birch should appear.
    composite = (x & ~31) | (y & 16) | (x & 15)
    yield composite,y,(1<<24)-(1<<12),-1,0,-1
    # Valid zero and valid maximum. Noncanonical padding and wrong parity,
    # both with internally consistent polynomial checks.
    for val in (0,(1<<63)-1):
        yield wire(val),b,0,-1,0,-1
    for u in (1,1<<64):
        yield pack(FIVE.extend(unpack(u,5,13),25),5),b,0,-1,0,-1
    rng=Random(2525)
    for _ in range(1600):
        yield rng.choice(ids[:170]),rng.choice(ids[:170]),rng.getrandbits(25),-1,0,-1

def fixture(d,ids):
    lines=[];expected=[];counts=[0,0,0]
    for j,(x,y,mask,at,flip,reset) in enumerate(orders(ids)):
        word=mix(unpack(x,5,25),unpack(y,5,25),[(mask>>i)&1 for i in range(25)])
        if 0<=at<25:
            word[at]^=flip&31
        s=None if at>=25 or flip>=32 or reset>=0 else read(word)
        if at>=0 or reset>=0:
            assert s is None
        elif x==((wire(ROWAN)&~16)|(wire(ALDER)&16)) and y==wire(ALDER):
            assert s==T and wire(s) not in (x,y)
        elif s is not None:
            assert wire(s)==x or wire(s)==y
        counts[2 if reset>=0 else int(s is not None)]+=1
        lines.append(f'{j} {x:x} {y:x} {mask:x} {at} {flip} {reset} {int(s is not None)} {s or 0:x}')
        expected.append(f'FRAME {j} {pack(word,5):032x} {int(reset<0)} {int(s is not None)} {s or 0:016x}')
    (d/'orders.txt').write_text('\n'.join(lines)+'\n')
    return expected,counts
