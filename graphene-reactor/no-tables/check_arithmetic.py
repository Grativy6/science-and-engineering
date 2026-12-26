"""Certify two table-free partitions. Python 3.9+, with ../one-clock/check_one_clock.py.

The ranges are generated for the audit only. The deployed decoder in
arithmetic_ticks.h stores no table. See arithmetic.md for the proof.
"""
from fractions import Fraction as F
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"one-clock"))
from check_one_clock import Box, box, require, clock, a, a3, L, c, p, q, j, f, digits

N, Q = 1 << 22, 1 << 23
BASE, LOW = 1153926, 5432410
HIGH, TOP = 1946880, 6398900
l, r = clock(".1438844"), clock(".1438886")
e, half = F(53,1000), F(1,2)


def rows21():
    # Independent integer specification. No array of breakpoints as input.
    yield 0,0
    d = 0
    for stage in range(14):
        yield BASE+d, LOW+(55*d+31)//32
        if stage < 6:
            d = (29*d+26)//16
        elif stage < 13:
            d = (29*d)//8-74
    def back(n):
        g = 0
        for _ in range(n):
            g = 55*g//16+1536
        return g
    for k in range(5,-1,-1):
        g=back(k)
        yield HIGH-g, TOP-g


def rows31():
    yield 0,0
    for k in range(19):
        u=2**k
        for n in ([u, u+u//2] if 3<=k<=5 else [u]):
            yield BASE+n-1, LOW+min(2*n-2,3*n//2)
    for k in range(7,-1,-1):
        g=1536*(2**k-1)
        yield HIGH-g, TOP-g


def bound(lo,hi):
    # For the middle-heavy pulse: bound u/X from above using tick one.
    # Then bound u/X^2 from above AND below for the two possible tick-two pieces.
    left = (lo-half)/N-e
    ceiling=max(1-left/(2*c), (box(3*c-left)/p).hi)
    ceiling=min(ceiling,(L/l).hi)
    m = min((3*c-p*ceiling/l).lo,(2*c+(j-p)/(r*r)).lo)
    # For E, an ideal first reading no larger than 'right' is needed.
    right = (hi+half)/N+e
    min_first=min((3*c*(1-L/l)).lo,(2*c-q*L/l).lo)
    if min_first>right:
        return Q*(m-e),None
    floor=min(1-right/(3*c),(box(2*c-right)/q).lo)
    floor=max(floor,(1/r).lo)
    y=max((floor/r).lo,(floor*floor/L).lo)
    top=max((2*c-q*y).hi,(3*c-f*y).hi)
    return Q*(m-e),Q*(top+e)


def verify(rule,n):
    rows=list(rule())
    require(len(rows)==n and rows[0]==(0,0),"state count")
    margins=[]
    print("state first last cutoff M_clearance E_clearance (second-code units)")
    for k,(start,cut) in enumerate(rows):
        end=(rows[k+1][0] if k+1<n else N)-1
        require(0<=start<=end<N and 0<=cut<Q,"nonempty interval")
        if k:
            require(cut>rows[k-1][1],"cutoff order")
        m,u=bound(start,end)
        md=m-(cut-half)
        require(md>0,("M bound",k))
        if u is None:
            require(k==0,"unexpected E exclusion")
            print(k,start,end,cut,digits(md,6),"no E")
            continue
        ed=cut-half-u
        require(ed>0,("E bound",k))
        margins.extend((md,ed))
        print(k,start,end,cut,digits(md,6),digits(ed,6))
    require(sum((rows[k+1][0] if k+1<n else N)-v[0] for k,v in enumerate(rows))==N,"coverage")
    print("PASS",n,"states. All clearances exceed",digits(min(margins),8),"code units.")


def check():
    require(1<L<l<r<a3 and a*L<l*l and r*r<a3*a,"response pieces")
    require(j>p>0 and q>0,"signs")
    upper=max(2*c,(3*c-p/r).hi,(3*c-p/a3).hi,(3*c-f/(r*r)).hi)
    require(2*c*(1-L/l)>e+half/N and upper+e+half/N<1,"no clipping")
    verify(rows21,21)
    verify(rows31,31)


if __name__=="__main__":
    check()
