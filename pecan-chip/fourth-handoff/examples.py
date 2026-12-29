"""Exercise the old witness and all handoff calendars on the new format."""
from codebook import *
import json,random
from pathlib import Path
L=Path(__file__).resolve().parent
MAPLE=3000000000000000000
ASH=3576460752303423489
CEDAR=3216499925585494825
PINE=4155173304420532224
BIRCH=MAPLE+1
def otp(label):
    return int(f'{label:0128b}'[::-1],2)|((128-label.bit_count())<<128)|(255<<136)
def specimens():
    ex=json.loads((L/'ranks.json').read_text())
    q=list(map(int,ex['witness']['ids']))
    ids=[CEDAR,PINE,MAPLE,*q[:2],BIRCH,ASH,3074457345618258602,2459565876494606882,0,(1<<63)-1]
    ids.extend(1<<k for k in range(63))
    r=random.Random(3517)
    ids.extend(r.randrange(1<<63) for _ in range(96))
    for val in ids:yield otp(stored(val)),wire(val)
    z=otp(stored(MAPLE))
    for i in range(144):yield z^(1<<i),None
    for i in range(144):yield z&((1<<i)-1),None
    # Enrollment error controls preserve overall weight but break either
    # parity or the relation between halves.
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
    for n in range(5):
        for cuts in combinations(range(1,32),n):
            m=pick(cuts)
            for left,right in ((CEDAR,PINE),(PINE,CEDAR)):
                yield left,right,m,cuts
    ex=json.loads((L/'ranks.json').read_text())['witness']
    a,b,_=map(int,ex['ids'])
    yield a,b,pick(ex['cuts']),tuple(ex['cuts'])
def fixture(d,readbacks):
    words={s:w for s,w in zip((CEDAR,PINE,MAPLE,*map(int,json.loads((L/'ranks.json').read_text())['witness']['ids'][:2])),readbacks)}
    from functools import lru_cache
    @lru_cache(None)
    def previous(a):return wire(a,THREE)
    cached=lru_cache(None)(decode)
    results=[];tests=[];book={};totals=[]
    for n,(a,b,mask,cuts) in enumerate(schedules()):
        old=join(previous(a),previous(b),mask);actual=join(words[a],words[b],mask)
        x,y=cached(old,THREE),cached(actual)
        def result(v):return 0 if v is None else 1 if v==a else 2 if v==b else 3
        if len(cuts)<5:assert result(y)!=3
        else:assert y==BIRCH and result(y)==3
        results.append(f'FRAME {n} {actual:032x} {int(y is not None)} {y or 0:016x}')
        tests.append(f"{n} {words[a]:032x} {words[b]:032x} {nibble_pattern(mask):08x} {int(y is not None)} {y or 0:016x}")
        if len(cuts)>=len(totals):totals.append([[0]*4,[0]*4])
        totals[len(cuts)][0][result(x)]+=1;totals[len(cuts)][1][result(y)]+=1
        if len(cuts)<5:book[','.join(map(str,cuts))]=[result(x),result(y)]
    assert len(results)==72915 and len(book)==36457 and totals[4][0][3]>0
    assert book["1,2,3,18"]==[3,0]
    assert decode(join(previous(CEDAR),previous(PINE),pick((1,2,3,18))),THREE)==MAPLE
    (d/'orders.txt').write_text('\n'.join(tests)+'\n')
    return results,totals
