"""Exercise the old witness and all handoff calendars on the new format."""
from codebook import *
import json,random
from pathlib import Path
L=Path(__file__).resolve().parent
MAPLE=3000000000000000000
ASH=3576460752303423489
BIRCH=MAPLE+1
def otp(label):
    return int(f'{label:0128b}'[::-1],2)|((128-label.bit_count())<<128)|(255<<136)
def specimens():
    ex=json.loads((L/'ranks.json').read_text())
    q=list(map(int,ex['witness']['ids']))
    ids=[MAPLE,ASH,BIRCH,*q[:2],0,(1<<63)-1,1844674407370955161,614891469123651720]
    ids.extend(1<<k for k in range(63))
    r=random.Random(3517)
    ids.extend(r.randrange(1<<63) for _ in range(96))
    for val in ids:yield otp(stored(val)),wire(val)
    z=otp(stored(MAPLE))
    for i in range(144):yield z^(1<<i),None
    for i in range(144):yield z&((1<<i)-1),None
    # Every single exchange inside the high half keeps its original
    # population, but breaks the relationship to the other half.
    for b in range(64):
        # Both halves change together. Complement still holds, parity fails.
        yield otp(stored(MAPLE)^(1<<b)^(1<<(64+b))),None
    for i in range(64):
        # Change one member of each complementary value in two different
        # pairs, leaving total weight and its stored check byte unchanged.
        x=stored(MAPLE); j=(i+1)%64
        if ((x>>i)^(x>>j))&1:yield otp(x^(1<<i)^(1<<j)),None
    yield otp(int("c45a97d0d3a6b17f83cf009ce4b92776",16)),None
    yield otp(int("445a97d0d3a6b17f83cf009ce4b92776",16)),None
def nibble_pattern(mask):return sum(1<<i for i in range(32) if mask>>(124-4*i)&1)
def schedules():
    for n in range(4):
        for cuts in combinations(range(1,32),n):
            m=pick(cuts)
            for left,right in ((MAPLE,ASH),(ASH,MAPLE)):
                yield left,right,m,cuts
    ex=json.loads((L/'ranks.json').read_text())['witness']
    a,b,_=map(int,ex['ids'])
    yield a,b,pick(ex['cuts']),tuple(ex['cuts'])
def fixture(d,readbacks):
    words={s:w for s,w in zip((MAPLE,ASH,BIRCH,*map(int,json.loads((L/'ranks.json').read_text())['witness']['ids'][:2])),readbacks)}
    results=[];tests=[];book={};totals=[]
    for n,(a,b,mask,cuts) in enumerate(schedules()):
        old=join(stored(a),stored(b),mask);actual=join(words[a],words[b],mask)
        x,y=decode(old,True),decode(actual)
        def result(v):return 0 if v is None else 1 if v==a else 2 if v==b else 3
        if len(cuts)<4:assert result(y)!=3
        else:assert y==MAPLE and result(y)==3
        results.append(f'FRAME {n} {actual:032x} {int(y is not None)} {y or 0:016x}')
        tests.append(f"{n} {words[a]:032x} {words[b]:032x} {nibble_pattern(mask):08x} {int(y is not None)} {y or 0:016x}")
        if len(cuts)>=len(totals):totals.append([[0]*4,[0]*4])
        totals[len(cuts)][0][result(x)]+=1;totals[len(cuts)][1][result(y)]+=1
        if len(cuts)<4:book[','.join(map(str,cuts))]=[result(x),result(y)]
    assert len(results)==9985 and len(book)==4992 and totals[3][0][-1]==450
    assert decode(join(stored(MAPLE),stored(ASH),pick((8,16,24))),True)==BIRCH
    assert decode(join(wire(MAPLE),wire(ASH),pick((8,16,24)))) is None
    (d/'orders.txt').write_text('\n'.join(tests)+'\n')
    return results,totals
