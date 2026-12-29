"""Exact binary projections, with no sampling of IDs. Python 3.11 or newer."""
from codebook import *
from collections import Counter
import json,sys
from pathlib import Path
LIMIT=(1<<128)-1
OLD=Path(__file__).resolve().parent
def matrix(taps=TAPS,parity=False):
    # Bit sets of input columns for each printed bit. Deliberately compute
    # the multiply-by-9 map as x^3+1 and reduce high terms, independently
    # of the shift-and-feedback encoder.
    def product(a,b):
        r=0
        for j in range(4):
            if b>>j&1:r^=a<<j
        for j in (6,5,4):
            if r>>j&1:r^=19<<(j-4)
        return r
    for k in set(taps):
        for digit in range(16):assert product(k,digit)==term(digit,k)
    w=63 if parity else 64
    u=[(1<<w)-1]+[1<<i for i in range(63)] if parity else [1<<i for i in range(64)]
    rows=[0]*64
    for i in range(16):
        for j in range(16):
            k=taps[(j-i)%16]
            for b in range(4):
                t=product(k,1<<b)
                for z in range(4):
                    if t>>z&1: rows[60-4*i+z]^=u[60-4*j+b]
    full=rows+u
    for b in range(w):
        x=upper(1<<b) if parity else 1<<b
        assert sum(((v>>b)&1)<<j for j,v in enumerate(full))==((x<<64)|mix(x,taps))
    return full
def basis(rows,mask):
    piv={}
    while mask:
        i=mask.bit_length()-1;mask^=1<<i;x=rows[i]
        while x:
            k=x.bit_length()-1
            if k not in piv:
                piv[k]=x;break
            x^=piv[k]
    return piv
def kernel(piv,w):
    x=1<<next(j for j in range(w) if j not in piv)
    for j in sorted(piv):
        if (piv[j]&x).bit_count()&1:x|=1<<j
    assert x and all((x&row).bit_count()%2==0 for row in piv.values())
    return x
def classify(a,b,w):
    return int(len(a)==w)+int(len(b)==w)
def witness(cuts,d1,d2,taps,target):
    ids=[target^d1,target^d2,target]
    ws=[wire(x,taps) for x in ids]
    assert len(set(ids))==3 and join(ws[0],ws[1],pick(cuts))==ws[2]
    return dict(cuts=list(cuts),ids=list(map(str,ids)),words=[render(x) for x in ws])
def ranks_for(rows,cuts):
    mask=pick(cuts)
    return basis(rows,mask),basis(rows,LIMIT^mask)
def check(certificate=None):
    full=matrix();prev=matrix(THREE,True);real=matrix(TAPS,True)
    summary={'columns':['neither','one','both'],'taps':list(TAPS),'wire64':[],'old63':[]}
    for k in range(5):
        bins=[[0]*3 for _ in range(2)]
        for cuts in combinations(range(1,32),k):
            a,b=ranks_for(full,cuts);p,q=ranks_for(prev,cuts)
            ranks=[len(a),len(b)]
            assert max(ranks)==64,(cuts,ranks)
            bins[0][classify(a,b,64)]+=1
            bins[1][classify(p,q,63)]+=1
            if certificate is not None:
                m=speaker_mask(cuts)
                assert certificate.pop(m)==ranks
                assert certificate.pop(m^0xffffffff)==ranks[::-1]
        summary['wire64'].append(bins[0]);summary['old63'].append(bins[1])
        print(k,'changes, new',bins[0],'previous',bins[1],flush=True)
    assert sum(map(sum,summary['wire64']))==36457
    assert summary['old63'][4]==[163,30118,1184]
    if certificate is not None:assert not certificate
    earlier=[3216499925585494825,4155173304420532224,3000000000000000000]
    cuts=(1,2,3,18)
    assert join(wire(earlier[0],THREE),wire(earlier[1],THREE),pick(cuts))==wire(earlier[2],THREE)
    assert decode(join(wire(earlier[0]),wire(earlier[1]),pick(cuts))) is None
    stat=[0]*3;best=None
    for cuts in combinations(range(1,32),5):
        a,b=ranks_for(real,cuts)
        r=classify(a,b,63)
        stat[r]+=1
        if r:continue
        spans=[y-x for x,y in zip((0,*cuts),(*cuts,32))]
        score=(max(spans),sum(k*k for k in spans),cuts)
        if best is None or score<best[0]:best=score,kernel(a,63),kernel(b,63)
    assert best
    score,i,j=best
    summary['five63']=stat
    summary['witness']=witness(score[-1],i,j,TAPS,3000000000000000001)
    print('5 changes, new',stat,summary['witness'])
    return summary
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    import argparse
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--save',action='store_true')
    cmd.add_argument('--compare',type=Path)
    args=cmd.parse_args()
    other=None
    if args.compare:
        data=[tuple(map(int,s.split())) for s in args.compare.read_text().splitlines()]
        other={i:[4*x,4*y] for i,x,y in data}
        assert len(data)==len(other)==72914
    s=check(other)
    if args.save:
        with (OLD/'ranks.json').open('x') as h:json.dump(s,h,indent=2);h.write('\n')
    else:assert s==json.loads((OLD/'ranks.json').read_text())
