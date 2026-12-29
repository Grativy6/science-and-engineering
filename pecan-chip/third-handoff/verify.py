"""Exact binary projections, with no sampling of IDs. Python 3.11 or newer."""
from codebook import *
from collections import Counter
import json,sys
from pathlib import Path
LIMIT=(1<<128)-1
OLD=Path(__file__).resolve().parent
def matrix(old=False,parity=False):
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
    for k in set(TAPS):
        for digit in range(16):assert product(k,digit)==term(digit,k)
    w=63 if parity else 64
    u=[(1<<w)-1]+[1<<i for i in range(63)] if parity else [1<<i for i in range(64)]
    rows=[0]*64
    for i in range(16):
        for j in range(16):
            k=(int(i==j) if old else TAPS[(j-i)%16])
            for b in range(4):
                t=product(k,1<<b)
                for z in range(4):
                    if t>>z&1: rows[60-4*i+z]^=u[60-4*j+b]
    full=rows+u
    for b in range(w):
        x=upper(1<<b) if parity else 1<<b
        assert sum(((v>>b)&1)<<j for j,v in enumerate(full))==((x<<64)|(x if old else mix(x)))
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
def audit(rows,w,n):
    stats=Counter();example=None
    for cuts in combinations(range(1,32),n):
        m=pick(cuts)
        a=basis(rows,m);b=basis(rows,LIMIT^m)
        ok=(len(a)==w)+(len(b)==w)
        stats[ok]+=1
        if not ok and not example:
            example=(cuts,kernel(a,w),kernel(b,w))
    return [stats[i] for i in range(3)],example
def check():
    a=matrix();b=matrix(True,True)
    summary={'columns':['neither','one','both'],'taps':list(TAPS),'wire64':[],'old63':[]}
    for n in range(4):
        s,_=audit(a,64,n);p,_=audit(b,63,n)
        print(n,'switches, new',s,'old',p,flush=True)
        assert not s[0]
        summary['wire64'].append(s);summary['old63'].append(p)
    assert sum(map(sum,summary['wire64']))==4992
    assert sum(r[0] for r in summary['old63'])==2255
    # Four changes, here on the actual parity-constrained 63-bit serials.
    stat,ex=audit(matrix(False,True),63,4)
    assert ex
    cuts,i,j=ex
    target=3*10**18
    xs=[target^i,target^j,target]
    assert len(set(xs))==3 and join(wire(xs[0]),wire(xs[1]),pick(cuts))==wire(target)
    summary['four63']=stat
    summary['witness']=dict(cuts=list(cuts),ids=list(map(str,xs)),words=[render(wire(x)) for x in xs])
    print('4 changes, new 63',stat,summary['witness'])
    return summary
if __name__=='__main__':
    s=check()
    if '--save' in sys.argv:
        with (OLD/'ranks.json').open('x') as h:json.dump(s,h,indent=2);h.write('\n')
    else:assert s==json.loads((OLD/'ranks.json').read_text())
