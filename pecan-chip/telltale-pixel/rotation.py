"""All cyclic starts and every split between two different wrong cards."""
from study import *
from bisect import bisect_left
from itertools import permutations

def differences(cards):
    return {(i,j):[n for n,(x,y) in enumerate(zip(cards[i],cards[j])) if x!=y]
            for i,j in permutations(range(6),2)}

def windows(d,start):
    # First mismatch on the left must wait until after the left prefix.
    # Last mismatch on the right must already be gone when the suffix begins.
    first={};last={}
    for key,spots in d.items():
        cut=bisect_left(spots,start)
        first[key]=(spots[cut%len(spots)]-start)%SIZE
        last[key]=(spots[cut-1]-start)%SIZE
    for a,b,w in permutations(range(6),3):
        yield a,b,w,1+last[b,w],first[a,w]

def cycle(s,p):return s[p:]+s[:p]
def tally(d,start):
    return sum(max(0,hi-lo+1) for a,b,w,lo,hi in windows(d,start))

def literal(cards,start):
    # Independent enumeration. Advance the cut one pixel at a time.
    r=[cycle(s,start) for s in cards]
    count=0
    for a,b,w in permutations(range(6),3):
        left=0
        right=sum(y!=z for y,z in zip(r[b],r[w]))
        for x,y,z in zip(r[a],r[b],r[w]):
            left+=x!=z
            right-=y!=z
            count+=(left==0 and right==0)
    return count

def analyze_order():
    cards=list(images().values())[:6]
    d=differences(cards)
    all_counts=[tally(d,p) for p in range(SIZE)]
    good=[p for p,n in enumerate(all_counts) if n==0]
    assert good==[*range(9254,10409),*range(13825,16702)]
    assert all_counts[0]==40616 and max(all_counts)==all_counts[55*192]==205488
    good_rows=[k//192 for k in good if k%192==0]
    assert good_rows==[*range(49,55),*range(73,87)]
    for row in [0,55,78]:
        assert literal(cards,row*192)==all_counts[row*192]
    # 22A to 21B, expected 22B. Then a return to 21B in the rotated order.
    y,x,t=[cycle(cards[i],78*192) for i in (1,2,3)]
    l,r=SIZE-78*192,SIZE-78*192+12000
    two=y[:l]+x[l:r]+y[r:]
    assert two==t and x!=t and y!=t
    # Genuine 22B vanishes just before the last read. That pixel is shared.
    assert t[:-1]+x[-1]==t
    print('PASS',SIZE,'starts × 120 triples × 24575 cuts via exact intervals')
    print('PASS 4032 successful starts, 20 whole rows',good_rows)
    print('PASS direct counts for rows 0, 55 and 78:',all_counts[0],all_counts[55*192],all_counts[78*192])
    print('PASS identical wrong pair at two changes and late departure control')
    return all_counts[::192]

if __name__=='__main__':analyze_order()
