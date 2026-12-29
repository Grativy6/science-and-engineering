"""Try short relays on the original chips with new mirrored allocations."""
from specimens import *
from itertools import combinations
import fold
def joined(x,y,mask):
    # Index 0 controls the most significant printed digit.
    return sum((x if mask>>i&1 else y)&(15<<(124-4*i)) for i in range(32))
def mask_for(edges):
    m=0
    for i in range(32):
        if sum(i>=k for k in edges)%2==0:m|=1<<i
    return m
def plan():
    x=fold.encode(3_000_000_000_000_000_000)
    y=x^(3<<124)^(3<<64)^(3<<60)^3
    z=joined(x,y,mask_for((8,16,24)))
    assert z!=x and z!=y and all(fold.decode(q)!=None and lab.legal(q) and fold.encode(fold.decode(q))==q for q in (x,y,z))
    summary=[]
    for m in range(4):
        counts=dict(first=0,second=0,other=0,reject=0)
        for cuts in combinations(range(1,32),m):
            for mask in [mask_for(cuts),mask_for(cuts)^0xffffffff]:
                w=joined(x,y,mask)
                typ='first' if w==x else 'second' if w==y else 'reject' if fold.decode(w)==None else 'other'
                counts[typ]+=1
        assert bool(counts['other'])==(m==3)
        summary.append(counts)
    assert summary[1]['reject']==62
    edges=[(i,) for i in range(1,32)]+[(),(8,24),(8,16,24),(15,16,17)]
    routes=[mask_for(v) for v in edges]+[0]
    info=dict(words=[h(x),h(y),h(z)],ids=[str(fold.decode(w)) for w in (x,y,z)],counts=summary,
              picks=[f'{k:08x}' for k in routes],heard=[h(joined(x,y,m)) for m in routes])
    return info
