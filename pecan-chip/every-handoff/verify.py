"""Check the field, schedule counts, implementation and limits of the claim."""
from codebook import *
from pathlib import Path
from itertools import product
from math import comb
from tempfile import TemporaryDirectory
from random import Random
import json, re, sys, subprocess as sp
L=Path(__file__).resolve().parent

def arithmetic():
    for field,k,n in [(FIVE,13,25),(BYTE,8,15)]:
        for a in range(1,field.size):
            assert field.mul(a,field.inv[a])==1
        taps=field.weights(k,k)
        for degree in range(k):
            direct=[field.product([p]*degree) for p in field.points[:n]]
            assert direct==field.extend(direct[:k],n)
            for i in range(n-k):
                assert direct[i+k]==reduce(xor,map(field.mul,taps,direct[i:i+k]))
    masks=list(map(lambda v:int(v,16),re.findall(r"65'h([0-9a-f]+)",(L/'next_mark.sv').read_text())))
    assert len(masks)==5
    assert (L/'project.sv').read_text().startswith((L/'next_mark.sv').read_text())
    for i in range(65):
        w=1<<i
        expected=FIVE.extend(unpack(w,5,13),25)
        for m in expected[13:]:
            computed=sum(((w & mask).bit_count()%2)<<j for j,mask in enumerate(masks))
            assert computed==m
            w=((w<<5)|m)&((1<<65)-1)
    rng=Random(513)
    for s in [0,COUNT-1,A,B,T,ROWAN,ALDER,*(1<<i for i in range(63)),*(rng.randrange(COUNT) for _ in range(240))]:
        assert stored(s).bit_count()==64
        for small,fn in [(False,encode),(True,narrow)]:
            y=fn(s)
            assert read(y,small)==s and read(y[:-1],small) is None
            for j in range(len(y)):
                changed=y.copy();changed[j]^=1
                assert read(changed,small) is None

def counts(x,y):
    # Running totals by last speaker, number of changes, still possible names.
    from collections import Counter
    states=Counter({(-1,0,3):1})
    for a,b in zip(x,y):
        nxt=Counter()
        for (last,n,ok),weight in states.items():
            for src in range(2):
                nxt[src,n+int(last>=0 and src!=last),ok&(3 if a==b else 1<<src)]+=weight
        states=nxt
    result=[]
    for n in range(len(x)):
        row=[sum(states[src,n,kind] for src in range(2)) for kind in (1,2,0)]
        assert sum(row)==2*comb(len(x)-1,n)
        result.append([n,*row,0])
    eq=sum(a==b for a,b in zip(x,y))
    assert sum(r[1] for r in result)==sum(r[2] for r in result)==1<<eq
    return result

def narrow_check(s,t):
    x,y=narrow(s),narrow(t)
    def triples(v):return [tuple(v[i:i+3]) for i in range(0,len(v),3)]
    # Every individual pair of bytes and every switch inside one triple.
    def triple(v):a,b=divmod(v,16);return a,b,a^b
    options=[triple(j) for j in range(256)]
    for u,v,mask in product(options,options,product([0,1],repeat=3)):
        p,q,r=w=mix(u,v,mask)
        if p^q==r:assert tuple(w) in (u,v)
    # Explicitly replay all outer byte choices on this pair.
    right=triples(y);left=triples(x);accepted=0
    for m in product([0,1],repeat=15):
        w=[c for row in mix(left,right,m) for c in row]
        r=read(w,True)
        assert r in (s,t,None)
        accepted+=int(r is not None)
    return dict(inner=256*256*8,outer=32768,outer_accepted=accepted,orders=1<<45)

def boundary():
    x,y,z=map(encode,(ROWAN,ALDER,T))
    assert x[:12]==z[:12] and y[12:24]==z[12:24]
    assert (x[-1],y[-1],z[-1])==(27,2,11)
    prefix=x[:12]+y[12:24]
    assert read(prefix) is None
    assert all(read(prefix+[m]) is None for m in [x[-1],y[-1]])
    assert read(prefix+[(x[-1]&15)|(y[-1]&16)])==T
    third=imitate(T,[24])
    assert third not in (T,ROWAN,ALDER) and read(prefix+[encode(third)[-1]])==T
    assert 2*32**12<COUNT
    # Full-width split at the last step is outside the two-whole-speaker rule.
    return dict(left=str(ROWAN),right=str(ALDER),third=str(third),target=str(T),last=[27,2,11])

def long_run():
    full,tail=divmod(H+1,25)
    # Adjacent marks all change speaker until the requested count is reached.
    # A whole 25-mark alternating read reverses the next start.
    assert full%2==0 and full*25+tail-1==H and tail==10
    for first in (0,1):
        choices=[(i+first)%2 for i in range(25)]
        assert read(mix(encode(A),encode(B),choices)) is None
    partial=[min(i,tail-1)%2 for i in range(25)]
    assert read(mix(encode(A),encode(B),partial)) is None
    assert read(encode(B))==B
    return dict(changes=str(H),full=str(full),partial=tail,padded=str(full+1),clean_reads=str(H+1))

def verify(native=False):
    arithmetic()
    pairs=[(A,B),(ROWAN,ALDER)]
    results={'catalogue':str(COUNT),'prefix':boundary(),'long':long_run(),'four_bit':narrow_check(A,B)}
    for a,b in pairs:results[str(a)]=counts(encode(a),encode(b))
    if native:
        with TemporaryDirectory() as d:
            exe=Path(d)/'orders'
            sp.run(['g++','-std=c++17','-O2',L/'all_orders.cpp','-o',exe],check=True)
            for s,t in pairs:
                src=' '.join(map(str,encode(s)+encode(t)))+'\n'
                out=sp.check_output([exe],input=src,text=True)
                table=[list(map(int,l.split())) for l in out.splitlines()]
                assert table==results[str(s)]
                print("PASS all",sum(sum(r[1:]) for r in table),"orders",s,t,"totals",[sum(r[k] for r in table) for k in range(1,5)],flush=True)
    return results
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python with assertions on')
    data=verify('--all' in sys.argv)
    path=L/'checks.json'
    if '--record' in sys.argv:
        with path.open('x') as f:f.write(json.dumps(data,indent=2)+'\n')
    assert data==json.loads(path.read_text())
    print('PASS recurrence, both alphabets, exact prefix, split sample, third speaker')
    print(data['long'],data['four_bit'])
