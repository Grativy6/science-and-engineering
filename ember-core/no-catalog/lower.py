"""Independent lower bound for all valid listener priors. Not reader firmware."""
from math import lcm
import json
import sys


def count():
    # Enumerate capacity sets by canonical (smallest capacity, common period).
    forms=set()
    for mask in range(1,128):
        ks=[k for k in range(1,8) if mask & (1<<(k-1))]
        if len(ks)>=2:forms.add((min(ks),lcm(*ks)))
    states=patterns=attempts=0
    bands=[]
    for width in range(13,256):
        span=256-width
        signatures={}
        for m,L in forms:
            active=[k for k in range(m,8) if L%k==0]
            # For any capacity k the relative stock is congruent to -p mod k.
            # The true owner fields are marked in a bitset indexed by 7*r+k-1.
            columns={}
            for k in active:
                for phase in range(k):
                    columns[k,phase]=sum(1<<(7*r+k-1) for r in range((-phase)%k,width+1,k))
            for p in range(L):
                if not any(p%k==0 for k in active):continue
                if not any((p+width)%k==0 for k in active):continue
                # Build the spare mask directly from answers of all k, without
                # using the interval-ranking rules of the encoder.
                mask=0
                for b in range(span):
                    spare=(p-b)%m
                    if all((p-b)%k==spare for k in active):
                        mask |= 1<<b
                if not mask:continue
                slots=0
                for k in active:slots |= columns[k,p%k]
                signatures[mask]=signatures.get(mask,0)|slots
                attempts+=1
        n=sum(bits.bit_count() for bits in signatures.values())*span
        states+=n; patterns+=len(signatures)
        bands.append(n)
    if states<=1<<32:raise ArithmeticError("32-bit lower bound not established")
    print("PASS",len(forms),"period families",patterns,"distinct masks with width",states,"states")
    return dict(period_families=len(forms),nonempty_cases=attempts,patterns=patterns,
                distinguishable=states,smallest_bits=states.bit_length(),by_width=bands)


if __name__=="__main__":
    report=count()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(report,f,indent=1)
