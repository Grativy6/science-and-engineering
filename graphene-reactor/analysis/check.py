"""Exact optimality certificate plus a numerical replay table. Python 3.9+, standard library only."""
import csv
import sys
from pathlib import Path
from fractions import Fraction
from itertools import accumulate
from math import gcd

def require(ok, why):
    if not ok:
        raise ArithmeticError(why)

def hits(w,k):
    """12 successive pulses, 12 columns A-L. Numerators share denominator 2w."""
    def dose_num(t,i):
        d = abs((i-k*t+6) % 12 - 6)
        return 2 if w==12 else min(2, max(0, w+1-2*d))
    return [[dose_num(t,i) for i in range(12)] for t in range(12)]

def dominates(a,b):
    # Equal sum. A nonzero difference passing this test gives strict inequality
    # of the heat polynomials throughout 0 < decay < 1, see PROOF.md.
    require(sum(a)==sum(b),'unequal total')
    return min(accumulate(accumulate(x-y for x,y in zip(a,b))))>=0

def optimal(w):
    rows = {k: list(zip(*reversed(hits(w,k)))) for k in range(12)}
    feasible = {k:r for k,r in rows.items() if all(sum(h)==2*w for h in r)}
    require(set(feasible)=={k for k in range(12) if w%gcd(k,12)==0},'coverage test')
    # Lexicographic choice proposes a candidate only. The comparisons below prove it.
    witness={k:max(r) for k,r in feasible.items()}
    best=min(witness.values())
    tied=[]
    for k,v in witness.items():
        if v==best:
            require(all(dominates(best,r) for r in feasible[k]),'candidate upper bound')
            tied.append(k)
        else:
            require(dominates(v,best) and v!=best,'loser lower bound')
    return set(feasible),tied,best

def residual(w,x):
    # x=p/q sectors per pulse. Compute 2q * (total angular overlap in sectors - w).
    # Intersect each sector with 3 periodic copies of the plume, all in integer units.
    p,q=x.numerator,x.denominator
    def overlap(i,t):
        c=(2*i*q-2*t*p+12*q)%(24*q)-12*q
        return sum(max(0,min(a+q,w*q)-max(a-q,-w*q)) for a in (c-24*q,c,c+24*q))
    return tuple(sum(overlap(i,t) for t in range(12))-2*w*q for i in range(12))

def continuous():
    ends=sorted({Fraction(j,2*t) for t in range(1,12) for j in range(12*t+1)})
    require(len(ends)==505,'partition size')
    count=0
    for w in range(1,13):
        errors=[residual(w,x) for x in ends]
        roots={x for x,e in zip(ends,errors) if not any(e)}
        if w==12:
            require(roots==set(ends),'full plume')
            continue
        require(roots=={k for k in range(7) if w%gcd(k,12)==0},'boundary solutions')
        for a,b in zip(errors,errors[1:]):
            # A nonzero signed witness throughout the open interval. Scales at
            # endpoints may differ, but they preserve each residual's sign.
            require(any(x*y>=0 and (x or y) for x,y in zip(a,b)),'possible interior zero')
            count+=1
    return count

def sweep():
    for w in range(1,13):
        valid,win,coeff=optimal(w)
        print(f'{30*w:3}° plume | '+', '.join(f'{30*k}°' for k in win)+' | peak numerator '+''.join(map(str,coeff))+f' / {2*w}')
        for h2 in range(1,21):
            h=h2/2
            decay=2**(-1/h)
            optimum=sum(a*decay**i for i,a in enumerate(coeff))/(2*w)
            for k in range(12):
                matrix=hits(w,k)
                heat=[0.0]*12
                peak=0
                for tick in matrix:
                    require(sum(tick)==2*w,'per-pulse dose conservation')
                    heat=[decay*x+y/(2*w) for x,y in zip(heat,tick)]
                    peak=max(peak,max(heat))
                total=[sum(col)/(2*w) for col in zip(*matrix)]
                require(peak==max(heat),'run peak vs terminal')
                require((k in win)==(k in valid and abs(peak-optimum)<1e-11),'numerical cross-check')
                patches=''.join(chr(65+i) for i,a in enumerate(heat) if abs(a-peak)<1e-11)
                yield [30*w,h,30*k,min(total),max(total),max(total)-min(total),sum(d>0 for d in total),peak,max(heat),patches,int(k in valid),int(k in win)]

if __name__=='__main__':
    print(f'{continuous()} open intervals excluded with exact arithmetic.')
    rows=list(sweep())
    require(len(rows)==2880,'sweep size')
    print('All 2,880 numerical replays and all exact checks passed.')
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open('w',newline='',encoding='utf-8') as f:
            writer=csv.writer(f)
            writer.writerow('width_deg half_life_intervals advance_deg min_dose max_dose spread reached peak_over_run peak_at_end hottest_final_patches equal_dose optimal'.split())
            writer.writerows(rows)
