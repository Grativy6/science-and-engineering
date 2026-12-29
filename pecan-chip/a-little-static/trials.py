"""Generate full frames from independent serials and explicit delivered samples."""
from deps import *
from margins import PROFILES,classify,table
from functools import lru_cache
from random import Random
from dataclasses import dataclass
from itertools import product

@lru_cache(None)
def frame(s):return tuple(encode(s))+(0,)*7+(32,)
def clip(q):return max(0,min(31,q))
def little(v,w):return pack(reversed(v),w)
def change(v,w,j,x):
    return (v & ~(((1<<w)-1)<<(j*w)))|(x<<(j*w))
def base_symbol(x,side,lane):
    return 2*side+((x>>lane)&1)

@dataclass(frozen=True)
class Row:
    group:str
    a:int=T
    b:int=ELM
    sides:int=0
    slot:int=24
    lane:int=4
    actual:int=-1 # physical symbol, possibly supplied by the opposite port
    noise:int=0   # signed error from actual driver, in code steps
    q:int=-1      # if set, supply exactly this particular digitized value
    reset:int=-1
    bad:int=-1
    status:int=0
    common:bool=False
    jitter:tuple=()

@lru_cache(None)
def prepare(a,b,sides):
    x,y=frame(a),frame(b)
    v=tuple(y[k] if (sides>>k)&1 else x[k] for k in range(33))
    status=little([n>>5 for n in v],3)
    symbols=tuple(base_symbol(v[k],(sides>>k)&1,j) for k in range(33) for j in range(5))
    starts=tuple(little([c[i] for i in symbols],5) for c in PROFILES)
    return (little(x,8),little(y,8),status,symbols,starts,read(v[:25]))

def drive(t,i):
    x,y,status,syms,starts,serial=prepare(t.a,t.b,t.sides)
    lane=t.slot*5+t.lane
    target=syms[lane]
    actual=t.actual if t.actual>=0 else target
    values=[];verdict=[]
    for c,start in zip(PROFILES,starts,strict=True):
        if t.jitter or t.common:
            noise=t.jitter or (t.noise,)*165
            codes=[clip(c[k]+d) for k,d in zip(syms,noise,strict=True)]
            samples=little(codes,5)
            good=all(classify(c,q)==v for q,v in zip(codes,syms,strict=True))
        else:
            q=t.q if t.q>=0 else clip(c[actual]+t.noise)
            samples=change(start,5,lane,q)
            good=classify(c,q)==target
        values.append(samples)
        verdict.append(serial if good and t.bad<0 and t.reset<0 and t.status==0 else None)
    if t.status:status^=t.status<<(3*t.slot)
    line=' '.join([str(i),*[format(z,'x') for z in (x,y,t.sides,*values,status)],str(t.bad),str(t.reset)])
    flags=sum(int(v is not None)<<j for j,v in enumerate(verdict))
    answer=f'R {i} {7 if t.reset<0 else 0:x} {flags:x} '+' '.join(f'{v or 0:016x}' for v in verdict)
    return line,answer,verdict,target,actual

def rows():
    # The actual last mark is all zeros for serial 0 and all ones for 8.
    assert frame(0)[24]==0 and frame(8)[24]==31
    for i,j,lane,q in product(range(4),range(4),range(5),range(32)):
        s=8*(i&1);other=8*(j&1)
        x,y=(s,other) if i<2 else (other,s)
        yield Row('every sample',x,y,(i//2)*((1<<33)-1),lane=lane,actual=j,q=q)
    # Two genuine full words, differing or agreeing on the last high bit.
    # Exercise all port/bit pairs, including an altered same-port bit as a control.
    for i,j,e in product(range(4),range(4),range(-31,32)):
        s=ROWAN if i&1 else T
        other=(ROWAN if j&1 else ELM) if s!=ROWAN else (8 if j&1 else T)
        if i//2!=j//2:
            assert (frame(other)[24]>>4)==(j&1)
        x,y=(s,other) if i<2 else (other,s)
        yield Row('signed sweep',x,y,(i//2)*((1<<33)-1),actual=j,noise=e)
    # Exercise the original Ember pair on either input through ready.
    for k,lane,side in product(range(33),range(5),range(2)):
        s=(T,ELM)[side]
        for e in (-3,-2,0,2,3):
            yield Row('edge of band',sides=side*((1<<33)-1),slot=k,lane=lane,noise=e)
        # The other port really supplies this bit. Try the first hidden
        # sample and its one-step-short control for each encoding.
        want=base_symbol(frame(s)[k],side,lane)
        alt=base_symbol(frame((ELM,T)[side])[k],1-side,lane)
        for c in PROFILES:
            delta=table(c)[alt][want]
            for e in (delta,delta-(1 if delta>0 else -1)):
                yield Row('crossing boundary',sides=side*((1<<33)-1),slot=k,lane=lane,actual=alt,noise=e)
    for k in range(33):
        yield Row('late veto',bad=k)
        yield Row('reset',reset=k)
        yield Row('after reset')
        for mask in (1,2,4):yield Row('status',slot=k,status=mask)
    for side,e in product(range(2),range(-31,32)):
        yield Row('shared drift',sides=side*((1<<33)-1),noise=e,common=True)
    # False Birch from earlier studies. A valid signal cannot repair the
    # wrong name in the protected sequence.
    prefix=((1<<12)-1)<<12
    for q in range(32):
        yield Row('false Birch',ROWAN,ALDER,prefix,actual=2,q=q)
    # Legal switches at slots 7 and 14 where Hazel and Willow agree.
    from codebook import A,B
    for q in range(32):
        yield Row('legal handoffs',A,B,(1<<6)|(1<<13),q=q)
    rng=Random(52140)
    for _ in range(96):
        s=rng.randrange(1<<63)
        yield Row('bounded jitter',s,s,rng.getrandbits(33),jitter=tuple(rng.randint(-2,2) for _ in range(165)))
        yield Row('independent inputs',s,rng.randrange(1<<63),rng.getrandbits(33),jitter=tuple(rng.randint(-12,12) for _ in range(165)))

def emit(d):
    lines=[];totals={};grid=[[[[] for j in range(4)] for i in range(4)] for _ in PROFILES]
    with (d/'samples.txt').open('w') as f:
        for n,t in enumerate(rows()):
            v,w,ids,i,j=drive(t,n)
            f.write(v+'\n');lines.append(w)
            z=totals.setdefault(t.group,[0,0,0,0]);z[0]+=1
            for p,r in enumerate(ids):
                if r is not None:
                    assert r in (t.a,t.b)
                    z[p+1]+=1
                if t.group=='signed sweep':
                    if r is not None:grid[p][j][i].append(t.noise)
    for p,c in enumerate(PROFILES):
        for i,j in product(range(4),repeat=2):
            assert grid[p][j][i]==list(range(c[i]-c[j]-2,c[i]-c[j]+3))
    assert totals['every sample']==[2560,400,400,400]
    assert totals['signed sweep']==[1008,80,80,80]
    assert totals['bounded jitter']==[96]*4
    assert totals['shared drift']==[126,10,10,10]
    assert totals['edge of band']==[1650,990,990,990]
    for kind in ('late veto','reset','status','false Birch'):assert totals[kind][1:]==[0,0,0]
    return lines,dict(groups=totals,intervals=grid)
