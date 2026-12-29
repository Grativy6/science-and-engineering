"""The stored label stays u followed by ~u. On the new link only, the second half is ~mix(u)."""
from itertools import combinations
from functools import reduce
from operator import xor
M=(1<<64)-1
# Digit order on the bus is most significant first. x^4 = x+1.
THREE=(0,2,0,9,0,9,0,4,9,2,0,1,0,2,0,1)
TAPS=(1,0,2,0,1,1,0,1,0,9,1,0,1,2,13,1)
def double(a):
    return ((a<<1)&15)^(3 if a&8 else 0)
def term(x,k):
    if k==1:return x
    if k==2:return double(x)
    if k==4:return double(double(x))
    if k==9:return (x>>1)^(9 if x&1 else 0)
    if k==13:return term(term(x,9),9)
    if k==0:return 0
    raise ValueError(k)
def mix(u,taps=TAPS):
    digits=[int(c,16) for c in f'{u:016x}']
    lower=0
    for i in range(16):
        n=reduce(xor,(term(digits[(i+j)%16],v) for j,v in enumerate(taps)),0)
        lower=(lower<<4)|n
    return lower
def upper(serial):
    if not 0<=serial<1<<63:raise ValueError('serial must fit 63 bits')
    return (serial<<1)|(serial.bit_count()&1)
def stored(serial):
    u=upper(serial);return (u<<64)|(M^u)
def wire(serial,taps=TAPS):
    u=upper(serial);return (u<<64)|(M^mix(u,taps))
def decode(frame,taps=TAPS):
    if not 0<=frame<1<<128:return None
    s=frame>>65
    return s if wire(s,taps)==frame else None
def render(frame):
    return f'{frame:032X}'
def pick(cuts):
    if tuple(cuts)!=tuple(sorted(set(cuts))) or any(not 1<=i<32 for i in cuts):raise ValueError(cuts)
    return sum(15<<(124-4*i) for i in range(32) if sum(j<=i for j in cuts)%2==0)
def join(a,b,mask):
    return (a&mask)|(b&~mask)
def speaker_mask(cuts):
    if tuple(cuts)!=tuple(sorted(set(cuts))) or any(not 1<=i<32 for i in cuts):raise ValueError(cuts)
    mask=(1<<32)-1
    for i in cuts:mask^=(1<<32)-(1<<i)
    return mask
if __name__=='__main__':
    import sys
    for s in map(int,sys.argv[1:] or [3000000000000000000,3576460752303423489]):
        print(s,render(stored(s)),render(wire(s)),decode(wire(s)))
