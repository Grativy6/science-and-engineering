"""Separate truth model. Only stimulus files enter the Verilog test fixture."""
from deps import *
from itertools import combinations
from functools import lru_cache
from dataclasses import dataclass
from random import Random
import json
ELM=imitate(T,[24])
COLUMNS=["1010101","0110011","1100110","0001111","1011010"]
def tag(side,j):return tuple(int(v)^side for v in COLUMNS[j])
P=[sum(int(bits[i])<<j for j,bits in enumerate(COLUMNS)) for i in range(7)]
assert P==[21,6,19,24,13,30,11]
N=33
Z=(0,)*N
def one(i,v):
    return (0,)*i+(v,)+(0,)*(32-i)
def run_from(i,m):
    return (0,)*i+(m,)*(N-i)
def column_error(code,wire):
    return (0,)*25+tuple(v<<wire for v in code)+(0,)
@lru_cache(None)
def frame(s):return tuple(encode(s))+(0,)*7+(32,)
@lru_cache(None)
def decode(v):return read(v[:25]) if v[25:]==(0,)*7+(32,) else None
def as_int(parts,n):return pack(reversed(parts),n)
def qcode(side,value):return 4+16*side+8*value
@dataclass
class Trial:
    name:str
    a:int=T
    b:int=ELM
    side:tuple=Z
    mask:tuple=Z
    error:tuple=Z
    extra:tuple=Z
    qx:tuple=Z
    invalid:int=-1
    reset:int=-1
    def line(self,i):
        items=[frame(self.a),frame(self.b),self.side,self.mask,self.error,self.extra,self.qx]
        assert all(len(v)==N for v in items)
        text=' '.join(format(as_int(v,w),'x') for v,w in zip(items,(8,8,1,5,8,8,25),strict=True))
        return f'{i} {text} {self.invalid} {self.reset}'
    def judge(self):
        if self.reset>=0:return [None]*4
        a,b=frame(self.a),frame(self.b)
        expect=[];raw=[];pilots_ok=True;levels_ok=True
        for i in range(N):
            s=self.side[i];m=self.mask[i]
            ref=(a,b)[s][i] if i!=self.invalid else 127
            other=(a,b)[1-s][i]
            seen=((ref&~m)|(other&m))^self.error[i]
            expect.append(ref);raw.append(seen)
            # Complementary probes make a wrong-port lane disagree in every
            # occupied quiet slot, even with a new legal choice each time.
            pilots_ok &= (seen ^ (m if 25<=i<=31 else 0) ^ self.extra[i])==ref
            levels_ok &= (seen>>5)==(ref>>5)
            for j in range(5):
                q=qcode(s^((m>>j)&1),(seen>>j)&1)^((self.qx[i]>>(5*j))&31)
                levels_ok &= abs(q-qcode(s,(ref>>j)&1))<=2
        candidate=decode(tuple(expect))
        return [decode(tuple(raw)),candidate if raw==expect else None,
                candidate if pilots_ok else None,candidate if levels_ok else None]

def trials():
    all_b=(1,)*N
    rng=Random(54103)
    for s in [0,1,8,(1<<63)-1,ROWAN,ALDER,T,ELM,A,B,*(1<<i for i in range(63)),*(rng.randrange(1<<63) for _ in range(50))]:
        yield Trial('clean',s,A)
        yield Trial('clean',B,s,all_b)
    yield Trial('clean',A,B,tuple(int(i in (6,13)) for i in range(N)))
    for j in range(N):
        yield Trial('bad switch',invalid=j)
        yield Trial('reset',reset=j)
        yield Trial('restart')
        for bit in range(8):
            yield Trial('changed bit',error=one(j,1<<bit))
        # Different names, equal value at this position. Either port
        # may be the legitimate one. Every nonempty subset of five wires.
        peer=imitate(T,[j]) if j<25 else ELM
        assert frame(T)[j]==frame(peer)[j]
        for s in (0,1):
            ab=(peer,T) if s else (T,peer)
            for m in range(1,32):
                yield Trial('one equal slot',*ab,(s,)*N,one(j,m))
                if j<=24:
                    yield Trial('kept through probes',*ab,(s,)*N,run_from(j,m))
                    yield Trial('identical through probes',T,T,(s,)*N,run_from(j,m))
    for m in range(32):
        prefix=(0,)*12+(1,)*12+(0,)*9
        yield Trial('Birch',ROWAN,ALDER,prefix,one(24,m))
        yield Trial('invisible',mask=one(24,m))
        yield Trial('persistent',mask=run_from(24,m))
        yield Trial('same at ready',mask=one(32,m))
    # Arbitrary delivered levels for each side, data bit and lane.
    for s in (0,1):
        for v in (0,1):
            n=8 if v else 0
            assert frame(n)[24]==31*v
            for j in range(5):
                for q in range(32):
                    yield Trial('all sensor codes',n,n,(s,)*N,qx=one(24,(q^qcode(s,v))<<(5*j)))
    # A level from the other source looks identical after an offset
    # exactly large enough to land on the expected value.
    yield Trial('identical observation',mask=one(24,16),qx=one(24,16<<20))
    # Wire i takes the signal from another of the ten fixed drivers.
    # On a zero payload every data bit agrees. Probe changes are injected
    # at the receiver. Neither checker gets the source lane number.
    for s in (0,1):
        for i in range(5):
            for t in (0,1):
                for j in range(5):
                    if (s,i)==(t,j):continue
                    delta=tuple(x^y for x,y in zip(tag(s,i),tag(t,j),strict=True))
                    extra=column_error(delta,i)
                    # All data bits are zero. Different sides also differ
                    # by 16 in the level model.
                    yield Trial('wire exchange',0,0,(s,)*N,extra=extra,qx=run_from(24,(s^t)<<(5*i+4)))
    # All possible binary masks on each pilot column of a valid frame.
    for j in range(5):
        for err in range(128):
            yield Trial('pilot disturbances',extra=column_error([(err>>k)&1 for k in range(7)],j))
    for _ in range(128):
        s=tuple(rng.randrange(2) for _ in range(N))
        yield Trial('legal random',A,B,s)
        yield Trial('many crossings',A,B,s,tuple(rng.randrange(32) for _ in range(N)))
        # Bounded analog error, independently chosen on all 165 lane samples.
        e=tuple(sum((4^rng.randrange(2,7))<<(5*j) for j in range(5)) for _ in range(N))
        yield Trial('in band',T,T,s,qx=e)
        yield Trial('in band crossing',T,T,s,one(rng.randrange(N),rng.randrange(1,32)),qx=e)

def margin():
    words=[tag(s,j) for s in (0,1) for j in range(5)]+[(0,)*7,(1,)*7]
    hist=[0]*8
    for x,y in combinations(words,2):
        diff=[i for i in range(7) if x[i]!=y[i]]
        hist[len(diff)]+=1
        for k in (0,1,2):
            for missing in combinations(range(7),k):assert set(diff)-set(missing)
    assert min(i for i,x in enumerate(hist) if x)==3
    return hist

def emit(d):
    rows=[];counts={};cases={};unsafe=[];blind=[]
    with (d/'wires.txt').open('w') as f:
        for i,t in enumerate(trials()):
            f.write(t.line(i)+'\n')
            ids=t.judge()
            yes=sum(int(s is not None)<<j for j,s in enumerate(ids))
            rows.append(f'F {i} {0 if t.reset>=0 else 15:x} {yes:x} '+' '.join(f'{v or 0:016x}' for v in ids))
            r=counts.setdefault(t.name,[0]*5);r[0]+=1
            for j,s in enumerate(ids):
                if s is not None:r[j+1]+=1
                if s is not None and s not in (t.a,t.b):unsafe.append((t.name,j,t.mask[24],s))
            if t.name in ('Birch','invisible','persistent','same at ready'):
                cases.setdefault(t.name,[]).append([None if z is None else str(z) for z in ids])
            if t.name=='one equal slot' and ids[2]!=None:blind.append(next(j for j,m in enumerate(t.mask) if m))
    assert unsafe==[('Birch',0,k,T) for k in (16,18,20,22)]
    assert all(j<25 or j==32 for j in blind)
    assert counts['one equal slot']==[2046,2046,2046,1612,0]
    assert counts['kept through probes']==[1550,78,76,0,0]
    assert counts['identical through probes']==[1550,1550,1550,0,0]
    assert counts['invisible']==[32,32,32,32,1]
    assert counts['persistent']==[32,32,32,1,1]
    assert counts['same at ready']==[32,32,32,32,1]
    assert counts['identical observation']==[1,1,1,1,1]
    assert counts['wire exchange']==[90,90,90,0,40]
    assert counts['in band crossing']==[128,128,128,99,0]
    assert counts['clean']==[247]*5 and counts['in band']==[128]*5
    assert counts['all sensor codes']==[640,640,640,640,100]
    assert counts['changed bit']==[264,0,0,0,0]
    assert counts['bad switch']==[33,0,0,0,0]
    return rows,dict(columns=['trials','earlier','echo','pilot','levels'],groups=counts,examples=cases,distances=margin())
