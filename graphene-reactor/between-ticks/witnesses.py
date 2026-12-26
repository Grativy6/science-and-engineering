"""Construct concrete histories for every conflict by invert-and-replay."""
import csv
from fractions import Fraction as F
from itertools import combinations
import math
from pathlib import Path
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[1]/"one-clock")]
from check_reachable import TABLE, N, Q, hold, finish, forced_code
from check_one_clock import response, limit, require

low,high=.1438844,.1438886
a=math.exp(7/16)
p=.4*(2+a)
q=.4*(3-a)
l=math.exp(5*low)
L=math.exp(.4)
eps=.053


def decimal(v):
    return format(v,".15f")


def analog(t,d,s):
    def step(t0):
        return -math.expm1(-5*max(0,t-d-t0))
    return s*(step(0)-step(.35))+(2-2*s)*(step(.0875)-step(.2625))


def certify(label,t,d,e1,e2,expected):
    # Only the proposed inputs are rounded to decimals. Use the supplied
    # pulse shape and the actual time coordinates for acceptance.
    fields=list(map(decimal,(t,d,e1,e2)))
    period,delay,x,y=map(F,fields)
    require(F(".1438844")<=period<=F(".1438886") and 0<=delay<=limit,fields)
    require(max(abs(x),abs(y))<=F(".053"),fields)
    outer=F(4 if label=="M" else 6,5)
    i=forced_code(N*(response(period,delay,outer)+x))
    j=forced_code(Q*(response(2*period,delay,outer)+y))
    require(expected==i and finish(hold(i),j)==label,(label,fields,i,j))
    return (i,j,*fields)


def late(i):
    u=(i+.4999)/N+eps
    t=min(1-u/1.2,(.8-u)/q)
    z=min(math.exp(5*high),L/t)
    T=min(high,max(low,math.log(z)/5))
    delay=max(0,min(.08,math.log(t*z)/5))
    return certify("E",T,delay,-eps,eps,i)


def early(i,j):
    def point(s):
        first=(i-.4999*(1-s))/N-eps*(1-s)
        t=max(1-first/.8,(1.2-first)/p)
        d=math.log(l*t)/5
        return d,eps*(1-s),eps*(2*s-1),Q*(analog(2*low,d,.8)+eps*(2*s-1))
    bot=max(j-.5,point(0)[3])
    top=min(j+.5,point(1)[3])
    require(bot<top,"no overlap found")
    a0,a1=0.,1.
    for _ in range(60):
        s=(a0+a1)/2
        if point(s)[3]<(bot+top)/2:
            a0=s
        else:
            a1=s
    d,x,y,_=point(s)
    result=certify("M",low,d,x,y,i)
    require(result[1]==j,"second code mismatch")
    return result


def examples():
    ids=[1153925]+[i for i,_ in TABLE[1:]]
    others={b:late(b) for b in ids[1:]}
    for a0,b in combinations(ids,2):
        end=others[b]
        start=early(a0,end[1])
        yield (a0,b,end[1],*start[2:],*end[2:])


if __name__=="__main__":
    rows=list(examples())
    require(len(rows)==210 and len(set(r[:2] for r in rows))==210,"coverage")
    print("Representative histories for the first two groups:",rows[0])
    print("PASS. 210 conflicting pairs, 420 histories with both recorded codes verified.")
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open("x",encoding="ascii",newline="") as out:
            w=csv.writer(out,lineterminator="\n")
            w.writerow(["M_first","E_first","common_second","M_period","M_delay","M_noise1",
                        "M_noise2","E_period","E_delay","E_noise1","E_noise2"])
            w.writerows(rows)
