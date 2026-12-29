"""Expected verdicts from whole routes and interpolation. Slots here count from zero."""
from deps import *
from functools import lru_cache
from random import Random
import json

SA,SB=31,31<<5
def switch(m):
    return ((m&31)<<5)|(31^(m&31))
def value_mask(a,b,m):
    return (a&~m)|(b&m)
def legal(m):
    taps=[((m>>i)&1,(m>>(i+5))&1) for i in range(5)]
    return 0 if all(q==(1,0) for q in taps) else 1 if all(q==(0,1) for q in taps) else -1
SOURCES=tuple(map(legal,range(1024)))
assert SOURCES.count(-1)==1022
@lru_cache(None)
def frame(s):
    return tuple(encode(s))+(0,)*7+(32,)
def replace(v,i,b):
    return v[:i]+(b,)+v[i+1:]
def damaged(v,i,k):
    return replace(v,i,v[i]^k)
left=(SA,)*33;right=(SB,)*33
prefix=(SA,)*12+(SB,)*12+(SA,)*9
@lru_cache(None)
def blind(x):
    return read(x[:25]) if x[25:]==(0,)*7+(32,) else None
def judge(a,b,r):
    src=[SOURCES[k] for k in r]
    if -1 in src:return None
    return blind(tuple(y if k else x for x,y,k in zip(a,b,src,strict=True)))
def inventory():
    # First seven IDs are the earlier hardware specimens, then two
    # repeating-pattern controls, zero, the largest serial, 63 basis
    # values and the same fixed sample used for Every Handoff.
    rng=Random(3517)
    return [3216499925585494825,4155173304420532224,3000000000000000000,A,B,T,3576460752303423489,
            3074457345618258602,2459565876494606882,0,COUNT-1,*(1<<j for j in range(63)),
            *(rng.randrange(COUNT) for _ in range(96))]
def vectors():
    x,y,t=frame(ROWAN),frame(ALDER),frame(T)
    h,w=frame(A),frame(B)
    for s in inventory():
        yield 'whole A',frame(s),y,left
        yield 'whole B',x,frame(s),right
    # The *other* legitimate participant matches Birch on exactly the
    # tested payload position. Both legal choices must return Birch.
    for j in range(33):
        peer=frame(imitate(T,[j])) if j<25 else h
        assert peer[j]==t[j] and peer!=t
        for m in range(1024):
            yield 'equal at one slot',t,peer,replace(left,j,m)
    for m in range(32):
        yield 'last wire',x,y,replace(prefix,24,switch(m))
    for j in range(33):
        for k in range(8):
            yield 'selected bit upset',damaged(t,j,1<<k),y,left
            yield 'unused bit upset',t,damaged(y,j,1<<k),left
        yield 'reset',t,x,left,j
        yield 'after reset',t,x,left
        yield 'between edges',t,x,left,-1,j
    for i in range(1,26):
        for j in range(5):
            yield 'sticky',h,w,tuple([switch(1<<j)]*i+[SA]*(33-i))
    for m in range(1024):
        yield 'held pattern',t,t,(m,)*33
    # Legitimate handoffs and a genuine majority with mixed marks.
    yield 'equal switch',h,w,tuple(SB if i in (6,13) else SA for i in range(33))
    yield 'equal switch',w,h,tuple(SA if i in (6,13) else SB for i in range(33))
    for s in range(2):
        yield 'every gap',h,w,tuple([SA,SB][(j+s)%2] for j in range(33))
    # Force an out-of-boundary substitution after the observed selection.
    # At 25 the circuit observes a complete A port already presenting 01011.
    yield 'stale observation',replace(x,24,value_mask(x[24],y[24],16)),y,prefix
    yield 'intact Birch',t,t,left
    rng=Random(51025)
    sample=inventory()
    for _ in range(512):
        a,b=map(frame,rng.sample(sample,2))
        r=tuple(rng.choice((SA,SB)) for _ in range(33))
        yield 'random handoffs',a,b,r
        j,k=rng.sample(range(33),2)
        yield 'random pair of splits',a,b,replace(replace(r,j,switch(rng.randint(1,30))),k,switch(rng.randint(1,30)))
def encode_line(v,width):
    return pack(reversed(v),width)
def emit(d):
    answers=[];counts={}
    with (d/'frames.txt').open('w') as f:
        for i,(tag,x,y,r,*extra) in enumerate(vectors()):
            assert len(x)==len(y)==len(r)==33
            cut,glitch=(extra+[-1,-1])[:2]
            s=None if cut>=0 else judge(x,y,r)
            if tag in ('stale observation','intact Birch','between edges','after reset','unused bit upset'):
                assert s==T
            if tag in ('sticky','selected bit upset','random pair of splits','last wire','every gap'):assert s is None
            if tag=='equal switch':assert s==A
            if tag=='equal at one slot':
                assert s==(T if all(c in (31,992) for c in r) else None)
            if tag.startswith('whole'):assert s is not None
            if tag!='stale observation' and s is not None:
                assert frame(s) in (x,y)
            yes=s is not None
            counts.setdefault(tag,[0,0,0])[2 if cut>=0 else int(yes)]+=1
            f.write(f'{i} {encode_line(x,8):x} {encode_line(y,8):x} {encode_line(r,10):x} {cut} {glitch} {int(yes)} {s or 0:x}\n')
            answers.append(f'F {i} {int(cut<0)} {int(yes)} {s or 0:016x}')
    assert counts['equal at one slot']==[33*1022,66,0]
    assert counts['held pattern']==[1022,2,0]
    return answers,counts
