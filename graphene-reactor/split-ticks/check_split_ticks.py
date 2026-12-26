"""Check the asymmetric precision result. See split-ticks.md.

Run python -B check_split_ticks.py with ../one-clock/check_one_clock.py present.
No floating point, external packages, random search or hardware access.
"""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
# Run inside the checked-out experiment tree and reuse the arithmetic.
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[1]/"one-clock")]
from check_one_clock import (box, require, response, clock, a, a3, c, p,
                             q, j, f, h, L, limit, digits)

N, Q = 1 << 22, 1 << 23
lo, hi = F(".1438844"), F(".1438886")
l, r = clock(lo), clock(hi)
e = F(".053")
e1, e2 = e+F(1,2*N), e+F(1,2*Q)
A, B, C = 6398899, 4451542, 278475550
I0 = 1153926


def decode(i,j):
    if type(i) is not int or type(j) is not int or not (0 <= i < N and 0 <= j < Q):
        raise ValueError("expected 22-bit I and 23-bit J")
    return "M" if j >= A or j >= i+B or 81*j >= 140*i+C else "E"


def certify_decoder():
    require(lo == F(".1438865")-F(".0000021") and hi == F(".1438865")+F(".0000021"), "dial")
    require(1 < L < l < r < a*a and a*L < l*l and a3 < l*l < r*r < a3*a, "pieces")
    require(0 < q < p < j and c > 0, "signs")
    require(2*c*(1-L/l)-e1 > 0, "nonnegative")
    require(3*c-p/r+e1 < 1 and 2*c+e1 < 1 and 3*c-p/a3+e2 < 1 and
            3*c-f/(r*r)+e2 < 1, "unsigned codes")
    require(81*(Q-1)<2**32 and 140*(N-1)+C<2**32 and N-1+B<2**32, "integer bounds")

    # M lower bounds for a suitable test. A and B are inherited, with
    # separate grid sizes in the two coordinate allowances.
    half, s = F(1,2), F(70,81)
    require(half*l>1 and s*r<2*h and s*l<h, "M monotonicity")
    mA = Q*(2*c+(j-p)/(r*r)-e2)
    mB = Q*(3*c*(1-half)+p*(half*l-1)/a3-e2-half*e1)
    mC = 81*Q*(3*c-2*c*s+2*c*L*(s/l-h/(l*l))-e2-s*e1)
    for key,bd,cut in [("A",mA,A),("B",mB,B),("C",mC,C)]:
        require(bd>cut, "M "+key)
        print("M",key,"lower bound above",digits(bd.lo,5),"cut",cut)

    # E2 - slope*E1 is convex in its delay coordinate, so use the two
    # endpoints. The derivative in the clock has constant sign on each.
    def endpoints(t):
        require(2*f>t*q*r and (2*q>3*c*t*r or 2*q<3*c*t*l), "E endpoint slopes")
        for z in (l,r):
            yield 3*c-f/(z*z)-t*(2*c-q/z)
            yield 2*c-q*L/(z*z)-t*(3*c-3*c*L/z)

    for key,t,cut in [("A",F(0),A),("B",half,B)]:
        upper=max(w.hi for w in endpoints(t))
        cap=Q*(upper+e2+t*e1)
        require(cap<cut, "E "+key)
        print("E",key,"upper floor",cap//1)

    # The noise-only bottom-left E corner. Establish a global affine
    # ceiling tangent in the sense of supporting the E set at that point.
    X = 3*c*(1-L/l)-e
    Y = 2*c-q*L/(l*l)+e
    require(I0-F(1,2)<N*X<I0+F(1,2), "first E cell")
    t = F(5,8)
    require(2*f>t*q*r and 2*q<3*c*t*l, "support slopes")
    require(3*c-f/(r*r)-t*(2*c-q/r) < (Y-e)-t*(X+e), "E support at far end")
    require(2*81*t<140,"C support decreases across columns")
    i = I0+1
    cap = 81*(Q*(Y+t*(F(2*i+1,2*N)-X))+F(1,2))-140*i
    require(cap<C,"large columns")
    print("E C upper floor after first column",cap.hi//1)

    # First column only. Its right edge forces E's first tick onto piece one.
    R = F(2*I0+1,2*N)+e
    require(R < 3*c*(1-1/a), "no middle E first")
    w = 1-R/(3*c)
    require(w>0 and r<a*a, "E second necessarily middle")
    high_j = Q*(2*c-q*w*w/L+e)+F(1,2)
    require(5432409<high_j<5432410,"integer ceiling")
    require(81*5432409-140*I0<C,"first column C")
    print("First E column",I0,"J upper starts",digits(high_j.lo,9),
          "integer <= 5432409. C upper",81*5432409-140*I0)


# The last two fields are a *shared* noisy reading when present. For the
# other coordinate use (+e,-e) for M and (-e,+e) for E before rounding.
CASES = [
    (".07883632",  ".1438844",  None,         ".647593596"),
    (".078836216", ".1438844",  ".275117355", None),
    (".07883628",  ".14388446", None,         ".647593706"),
    (".07883609",  ".14388447", ".27511769",  None),
    (".07883623",  ".14388443", None,         None),
    (".078836219", ".14388442", None,         None),
]


def pair(case):
    md, et, x, y = CASES[case]
    md, et = F(md), F(et)
    require(0<=md<=limit and lo<=et<=hi,"history allowed")
    values = []
    for tick,shared,shift in [(1,x,e),(2,y,-e)]:
        m = response(tick*lo,md,2*c)
        z = response(tick*et,limit,3*c)
        if shared is None:
            values.append((m+shift,z-shift))
        else:
            same = box(shared)
            require(-e<same-m<e and -e<same-z<e,"shared noisy value")
            values.append((same,same))
    return values


def round_code(v, bits):
    scaled = v*(1<<bits)
    i = (scaled.lo+F(1,2))//1
    require(i-F(1,2)<scaled<i+F(1,2),"not strictly inside one cell")
    return i


def certify_cost():
    # Verify by exact rational intervals once per case and coordinate
    # precision, then count every integer pair without any nesting premise.
    data=[pair(j) for j in range(6)]
    cache={}
    def read(k,t,bits):
        key=k,t,bits
        if key not in cache:
            cache[key]=tuple(round_code(v,bits) for v in data[k][t])
        return cache[key]
    hits=[0]*6
    remain=[]
    for b1 in range(46):
        for b2 in range(46-b1):
            if b1<=20: k=0
            elif b2<=20: k=1
            elif b1==21: k=2
            elif b2==21: k=3
            elif (b1,b2)==(22,22): k=4
            elif (b1,b2)==(23,22): k=5
            else:
                remain.append((b1,b2))
                continue
            first=read(k,0,b1)
            second=read(k,1,b2)
            require(first[0]==first[1] and second[0]==second[1],(k,b1,b2))
            hits[k]+=1
    require(remain==[(22,23)] and sum(hits)==1080 and min(hits)>0,"allocation coverage")
    for k in range(6):
        u=read(k,0,22)
        v=read(k,1,23)
        require(decode(u[0],v[0])=="M" and decode(u[1],v[1])=="E","22+23 control")
    print("Collisions by family",hits,"total",sum(hits),"remaining",remain)
    print("Reversed split collision",read(5,0,23)[0],read(5,1,22)[0])
    print("Same two histories at 22+23",list(zip(read(5,0,22),read(5,1,23))))


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--codes",type=int,nargs=2,metavar=("I","J"))
    ns=arg.parse_args()
    if ns.codes:
        try:
            print(decode(*ns.codes))
        except ValueError as exc:
            arg.error(str(exc))
    else:
        certify_decoder()
        certify_cost()
        print("PASS. Exact finite checks, see split-ticks.md for continuous proof.")
