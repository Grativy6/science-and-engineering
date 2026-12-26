"""Reachable-state certificate. Run python -B check_reachable.py with ../one-clock/check_one_clock.py present.

The table is proposed data. Neither discovery by bisection nor its optimality
is assumed. The upper test checks every group. The lower test supplies
pairwise conflicts without assuming ordered groups or threshold decisions.
"""
from fractions import Fraction as F
from itertools import combinations
from bisect import bisect_right
import argparse
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[1]/"one-clock")]
from check_one_clock import a, a3, c, p, q, j, f, L, box, Box, clock, require

N, Q = 1 << 22, 1 << 23
eps = F(53,1000)
l, r = clock(".1438844"), clock(".1438886")
half, margin = F(1,2), F(1,10000)
# Inclusive first-code boundary, least second code classified as M.
TABLE = (
    (0, 0),
    (1153926, 5432410),
    (1153927, 5432412),
    (1153929, 5432416),
    (1153933, 5432423),
    (1153940, 5432435),
    (1153953, 5432457),
    (1153976, 5432497),
    (1154035, 5432599),
    (1154252, 5432974),
    (1155047, 5434348),
    (1157964, 5439390),
    (1168665, 5457885),
    (1207918, 5525730),
    (1351911, 5774608),
    (1715477, 6173548),
    (1882428, 6336170),
    (1929321, 6381847),
    (1942493, 6394677),
    (1946192, 6398280),
    (1947231, 6398901),
)
STARTS = tuple(i for i,k in TABLE)


def hold(i):
    if type(i) is not int or not 0 <= i < N:
        raise ValueError("expected a 22-bit first code")
    return bisect_right(STARTS, i)-1


def finish(state, second):
    if type(state) is not int or not 0 <= state < len(TABLE):
        raise ValueError("invalid state")
    if type(second) is not int or not 0 <= second < Q:
        raise ValueError("expected a 23-bit second code")
    return "M" if second >= TABLE[state][1] else "E"


def minimum(*args):
    return Box(min(box(x).lo for x in args), min(box(x).hi for x in args))


def maximum(*args):
    return Box(max(box(x).lo for x in args), max(box(x).hi for x in args))


def first_m(t):
    return maximum(2*c*(1-t), 3*c-p*t)


def first_e(t):
    return minimum(3*c*(1-t), 2*c-q*t)


def second_m(z):
    return minimum(3*c-p*z, 2*c+(j-p)*z)


def second_e(z):
    return maximum(2*c-q*z, 3*c-f*z)


def m_ratio(value):
    # Largest normalized delay permitted by M1 >= value.
    return maximum(1-value/(2*c), (3*c-value)/p)


def e_ratio(value):
    # Smallest normalized delay permitted by E1 <= value.
    return minimum(1-value/(3*c), (2*c-value)/q)


def covers():
    require(1 < L < l < r < a3 and a*L < l*l and r*r < a*a3, "piece ranges")
    require(0 < q < p < j and f>0, "signs")
    require(2*c*(1-L/l)>eps+half/N and
            maximum(2*c,3*c-p/r,3*c-p/a3,3*c-f/(r*r))+eps+half/N < 1, "codes in range")
    require(len(TABLE)==21 and STARTS[0]==0 and STARTS[-1]<N and
            all(a0<a1 for a0,a1 in zip(STARTS, STARTS[1:])), "partition")
    for index,(i,k) in enumerate(TABLE):
        last = STARTS[index+1]-1 if index+1<len(TABLE) else N-1
        require(hold(i)==hold(last)==index and 0<=k<Q, "lookup")
        # Lower bound all M in this group, including both rounding edges.
        target = (i-half)/N-eps
        tmax = minimum(L/l, m_ratio(target))
        low = Q*(minimum(3*c-p*tmax/l,2*c+(j-p)/(r*r))-eps)
        require(low>k-half, ("M", index))
        # If E1 cannot be low enough, the entire group is M-only.
        target = (last+half)/N+eps
        if first_e(L/l)>target:
            require(index==0 and k==0,"M-only group")
            continue
        tmin = maximum(1/r,e_ratio(target))
        zmin = maximum(tmin/r,tmin*tmin/L)
        high = Q*(second_e(zmin)+eps)
        require(high<k-half, ("E",index))
    print("Upper: 21 disjoint groups cover",N,"first codes, using strict rounding margins.")


def forced_code(value):
    j0 = (value.lo+half)//1
    require(0<=j0<Q and j0-half<value<j0+half, "not inside one cell")
    return j0


def e_witness(i):
    # Ideal first value and -eps select a point just inside the right rim.
    value = (i+half-margin)/N+eps
    t = e_ratio(value)
    require(1/r<t<L/l, ("E delay",i))
    # Use clock Z = min(r,L/t), actual delay coordinate v = t Z.
    # Both are in range by the previous inequalities. For the second
    # coordinate v/Z^2 = max(t/r,t^2/L), including equality.
    require(forced_code(N*(first_e(t)-eps))==i, ("E cell",i))
    return forced_code(Q*(second_e(maximum(t/r,t*t/L))+eps))


def m_sweep(i):
    # Keep X=l. Vary the ideal first reading and both error terms together,
    # continuously, between these two realizable endpoints of a path.
    t0 = m_ratio((i-half+margin)/N-eps)
    t1 = m_ratio(F(i,N))
    require(1 < l*t1 < l*t0 < L, ("M delay",i))
    require(forced_code(N*(first_m(t0)+eps))==i and
            forced_code(N*first_m(t1))==i, ("M cell",i))
    # The whole first-coordinate path is inside one cell. The second
    # coordinate is continuous before rounding, even at a slice change.
    return Q*(second_m(t0/l)-eps), Q*(second_m(t1/l)+eps)


def conflicts():
    # Deliberately separate from TABLE. The lower bound concerns *any*
    # deterministic encoder and any readout rule on the allowed records.
    ids = (1153925,1153926,1153927,1153929,1153933,1153940,1153953,
           1153976,1154035,1154252,1155047,1157964,1168665,1207918,
           1351911,1715477,1882428,1929321,1942493,1946192,1947231)
    require(len(set(ids))==len(ids)==21 and min(ids)>=0 and max(ids)<N, "21 inputs")
    m = {i:m_sweep(i) for i in ids[:-1]}
    e = {i:e_witness(i) for i in ids[1:]}
    checked = 0
    for i,higher in combinations(ids,2):
        J = e[higher]
        lo,hi = m[i]
        require(lo < J+half and hi > J-half and lo < hi, ("conflict",i,higher,J))
        checked += 1
    require(checked==210,"pair count")
    print("Lower: 21 first codes, all 210 pairs conflict.")
    # Additional consistency checks against the particular encoder.
    for i,higher in combinations(ids,2):
        J = e[higher]
        require(finish(hold(i),J)=="M" and finish(hold(higher),J)=="E","table replay")
    print("M first / E first / common second, neighboring representatives:")
    for i,higher in zip(ids,ids[1:]):
        print(i,higher,e[higher])
    print("PASS. Minimum 21 states, 5 binary bits. See reachable.md for the argument.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes",type=int,nargs=2,metavar=("I","J"))
    args=parser.parse_args()
    if args.codes is None:
        covers()
        conflicts()
    else:
        try:
            i,k=args.codes
            state=hold(i)
            print("state",state,"threshold",TABLE[state][1],"shape",finish(state,k))
        except ValueError as err:
            parser.error(str(err))
