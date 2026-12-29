"""Independent finite checks. Nothing here allocates real serials or alters earlier registrations."""
from specimens import *
from math import comb
import random
def check():
    names,rows=cases()
    assert len(rows)==80
    a,b,c,d,x,y,swap,clone=names
    # Independent parity calculation in seven columns, MSB shown first.
    def checkbits(t,n=128):
        word=f'{t:0{n}b}'[::-1]
        return sum(1<<j for j in range((n-1).bit_length()) if
                   sum(int(word[k]) for k in range(n) if k & (1<<j))%2)
    assert all(checkbits(t)==lab.address_check(t) for t in names)
    size=lab.size()
    # Count by adding or skipping each possible address.
    assert size==lab.count(128,64,0)
    assert size+127*lab.count(128,64,1)==comb(128,64)
    assert (1<<117)<size<(1<<118)
    rng=random.Random(17)
    indexes=[0,1,2,3_000_000_000_000_000_000,size-2,size-1]+[rng.randrange(size) for _ in range(256)]
    for i in indexes:assert lab.number(lab.assign(i))==i
    for z in (c,d,x,y):assert lab.assign(lab.number(z))==z
    assert not lab.legal(swap) and station.recover(station.row(d)^(3))==swap
    # Any number of participants on eight-bit examples. Enumerate all
    # nonempty subsets of seven octet pairs (14 names).
    small=[m for m in range(256) if pop(m)==4 and checkbits(m,8)==0]
    assert len(small)==14
    for subset in range(1,1<<14):
        group=[m for i,m in enumerate(small) if subset>>i&1]
        merged=255
        for z in group:merged &= z
        assert (pop(merged)==4)==(len(group)==1)
        if len(group)>1:assert pop(merged)<=2
    pair_count=0
    for m in range(1,255):
        for n in range(1,255):
            reply=m&n
            heard_lost=bool((m|n)&~reply)
            assert heard_lost==(m!=n)
            pair_count+=1
    assert names[7]==d and pop(d^x)==4 and ((d^x)&15)==15
    switches=[k for k,v in enumerate(rows[11:44]) if v['word']==h(d)]
    assert switches==list(range(3,32))
    assert rows[1]['word']==rows[0]['word'] and rows[1]['flag'][-1]=='0'
    assert rows[4]['word']==rows[5]['word'] and rows[4]['flag']==rows[5]['flag']
    assert rows[27]['word']==rows[4]['word'] and rows[27]['flag']=='1110110'
    assert 2**128-2>comb(131,65) and 2**128-2<=comb(132,66)
    changed=[]
    for i,j in combinations(range(128),2):
        word=d^bit(i)^bit(j);xor=checkbits(word)
        assert xor==i^j and xor!=0 and not lab.legal(word)
        if pop(word)==64:
            assert station.recover(station.row(d)^bit(127-i)^bit(127-j))==word
            changed.append([i,j,xor])
    assert len(changed)==4096
    return dict(names=str(size),balance=str(comb(128,64)),indexes=len(indexes),single_swaps=len(changed),
        pairs=pair_count,subsets=(1<<len(small))-1,new_sample=h(lab.assign(indexes[3])),handoffs=switches,
        eight_bit_names=small,one_swap_digits=sorted(set(z for i,j,z in changed)))
if __name__=='__main__':
    info=check()
    print(json.dumps(info,indent=2))
