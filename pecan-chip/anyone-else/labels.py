"""Selectable names for the hypothetical new factory. No writes to earlier records."""
from functools import lru_cache,reduce
from operator import xor
from math import comb

WIDTH=128
ALL=(1<<WIDTH)-1
def address_check(n):
    return reduce(xor,(i for i in range(WIDTH) if n>>i&1),0)
def legal(n):
    return 0<n<ALL and n.bit_count()==64 and address_check(n)==0
def size():
    # Seven simultaneous even-parity conditions on the position labels.
    return (comb(128,64)+127*comb(64,32))//128
@lru_cache(None)
def count(n,k,target):
    """Subsets of positions [0,n) with size k and address XOR target."""
    if k>n or k<0:return 0
    if not k:return int(target==0)
    return count(n-1,k,target)+count(n-1,k-1,target^(n-1))
def assign(index):
    """Map a unique integer to a unique 128-bit label. Allocation is a separate job."""
    if not 0<=index<size():raise ValueError('outside the factory range')
    k=64;target=0;out=0
    for i in reversed(range(WIDTH)):
        skip=count(i,k,target)
        if index>=skip:
            out|=1<<i
            k-=1;target^=i;index-=skip
    if index or not legal(out):raise ValueError("invalid result")
    return out
def number(n):
    if not legal(n):raise ValueError("not a factory label")
    total=target=0;k=64
    for i in reversed(range(WIDTH)):
        if (n>>i)&1:
            total+=count(i,k,target)
            k-=1;target^=i
    return total
if __name__=='__main__':
    import sys
    if len(sys.argv)==1:print(size(),"possible names, numbered from zero")
    elif sys.argv[1]=='read':print(number(int(sys.argv[2],16)))
    else:print(f'{assign(int(sys.argv[1])):032X}')
