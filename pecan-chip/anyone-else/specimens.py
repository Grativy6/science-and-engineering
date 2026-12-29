"""Actual prior pair, nearby newly allocated examples and two shifting senders."""
from pathlib import Path
import sys,json
from itertools import combinations
L=Path(__file__).resolve().parent
A=L/'records'
import labels as lab
class station:
    A=0xc45a97d0d3a6b17f83cf009ce4b92776
    B=0x445a97d0d3a6b17f83cf009ce4b92776
    @staticmethod
    def row(n):
        return int(f'{n:0128b}'[::-1],2) | ((128-n.bit_count())<<128) | (255<<136)
    @staticmethod
    def recover(word):
        n=int(f'{word&lab.ALL:0128b}'[::-1],2)
        return n if 0<n<lab.ALL and word==station.row(n) else None

def bit(i):return 1<<i
def h(x):return f'{x:032x}'
def pop(x):return x.bit_count()
def cases():
    a,b=station.A,station.B
    assert (a,b)==(station.A,station.B) and a&b==b and a^b==bit(127)
    # Select new examples as close as possible to the old by changing
    # only ones into zeroes. These are new virtual specimens.
    def nearby(x):
        candidates=[]
        for subset in combinations([i for i in range(128) if x>>i&1],pop(x)-64):
            y=x-sum(bit(i) for i in subset)
            if lab.legal(y):candidates.append(y)
        return candidates
    proposed=nearby(a); other=nearby(b)
    assert len(other)==1 and len(proposed)>1
    d=other[0];c=next(x for x in proposed if x!=d)
    low=d^15; high=d^(15<<116); swap=d^(3<<126)
    assert pop(c^d)==4 and pop(low^high)==8
    assert all(lab.legal(x) for x in [c,d,low,high])
    assert not lab.legal(swap) and pop(swap)==64
    names=[a,b,c,d,low,high,swap,d]
    assert len(set(names))==7
    all_on=2**32-1
    rows=[]
    def trial(tag,l=0,r=1,lm=all_on,rm=all_on):
        x=names[l];y=names[r]
        seen=0;lost=[];changed=(lm not in (0,all_on) or rm not in (0,all_on))
        for t in range(32):
            on=[]
            if lm>>t&1:on.append((x>>(124-4*t))&15)
            if rm>>t&1:on.append((y>>(124-4*t))&15)
            # Bit sets, avoiding use of the RTL reduction.
            out=sum(1<<i for i in range(4) if all(k>>i&1 for k in on))
            if any(k!=out for k in on):lost.append(t)
            seen=seen*16+out
        plain=seen not in (0,lab.ALL);same=plain and not lost
        flags=[plain,pop(seen)==64,lab.legal(seen),bool(lost),changed,same,same and not changed]
        rows.append(dict(key=tag,l=l,r=r,lm=f'{lm:08x}',rm=f'{rm:08x}',word=h(seen),lost=lost,
                         flag=''.join(str(int(k)) for k in flags)))
    trial('blue',lm=0)
    trial('pair')
    trial('amber',rm=0)
    trial('fresh',2,3)
    trial('d',2,3,lm=0)
    trial('copy',3,7)
    trial('final',3,4)
    trial('none',lm=0,rm=0)
    trial('swapped',6,3,rm=0)
    trial('four',4,3,rm=0)
    trial('both',4,5)
    for n in range(33):
        m=(1<<n)-1;trial(f'move{n}',4,5,m,all_on^m)
    for i in range(8):
        for j in range(i,8):trial(f'test{i}-{j}',i,j)
    return names,rows
