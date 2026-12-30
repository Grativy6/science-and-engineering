"""An unsampled, ideal button edge between two triples. No current flows."""
from rotation import *
from itertools import product

def boundary(cards, spots):
    # At each observation the new card is wholly present or the old one is.
    # b = number of completed reads at the button edge. d = instant of change.
    # The two events can occur in either order in the same gap.
    d=differences(cards)
    rank={pos:k for k,pos in enumerate(spots)}
    assert len(rank)==len(spots)
    groups=[[rank[p] for p in v if p in rank] for v in d.values()]
    lo=max(min(v) for v in groups)
    hi=min(max(v) for v in groups)
    return lo,hi

def certify():
    cards=list(images().values())[:6]
    six=taps(cards)
    # Read the same six locations in cyclic order. No simultaneous press sample.
    for row,count in [(0,0),(49,2877),(55,0),(78,1155)]:
        start=row*192
        full=cycle(list(range(SIZE)),start)
        lo,hi=boundary(cards,full)
        assert max(0,hi-lo)==count
        print('row',row,'safe between-read splits',count,'first / last completed reads',
              (lo+1,hi) if count else None)
    seq=sorted(six,key=lambda p:(p-78*192)%SIZE)
    assert seq==[16701,9247,9253,10408,10455,13824]
    assert boundary(cards,seq)==(2,3)
    # Observe card 0..5 at the 6 reads and separately at the press after read 3.
    # Enumerate all histories with <= 1 change, including a constant card.
    histories=set()
    for a,b in product(range(6),repeat=2):
        for cut in range(8):histories.add((a,)*cut+(b,)*(7-cut))
    assert len(histories)==186
    signatures=[tuple(s[p] for p in seq) for s in cards]
    count=matches=0
    for t,word in enumerate(signatures):
        for h in histories:
            actual=tuple(cards[i][p] for p,i in zip(seq,h[:3]+h[4:]))
            if actual==word:
                assert h[3]==t
                matches+=1
            count+=1
    print('PASS',count,'target/history pairs,',matches,'exact reads, zero wrong press identities')
    # The finest report the exact same fixed schedule could give.
    answers=defaultdict(list)
    for h in histories:
        readings=tuple(cards[i][p] for p,i in zip(seq,h[:3]+h[4:]))
        answers[readings].append(h[3])
    proved={r:labels[0] for r,labels in answers.items() if len(set(labels))==1}
    recoverable=sum(len(answers[r]) for r in proved)
    assert len(answers)==44 and recoverable==46 and recoverable-matches==8
    assert all(proved[r]==i for i,r in enumerate(signatures))
    print('PASS 44 observed strings,',recoverable,'decidable histories,',186-recoverable,'ambiguous,',recoverable-matches,'extra recoverable')
    # Three distinguishers each side. For target 22B all three have a
    # different neighbor that shares every bit except this one in the triple.
    for i in range(6):
        t=3
        wrong=next(c for c in range(6) if c!=t and all(
            cards[t][seq[j]]==cards[c][seq[j]] for j in (range(3) if i<3 else range(3,6)) if i!=j))
        hist=([wrong]*4+[t]*3) if i<3 else ([t]*3+[wrong]*4)
        read=hist[:3]+hist[4:]
        assert hist[3]!=t and [j for j in range(6) if cards[read[j]][seq[j]]!=cards[t][seq[j]]]==[i]
    print('PASS removing each of the six reads admits a one-change counterexample')
    # Tightness at both sides of row 78. Treat edge, samples and switch as distinct events.
    full=cycle(list(range(SIZE)),78*192)
    assert boundary(cards,full)==(18853,20008)
    for b in (18853,20009):
        prefix,suffix=(2,0) if b==18853 else (0,2)
        assert all(cards[0][p]==cards[prefix if j<b else suffix][p] for j,p in enumerate(full))
    print('PASS preceding and following gaps can both misidentify the pressed card')
    # Six good readings do not pin the middle after two changes.
    h=[3,3,3,2,3,3,3]
    assert h[3]!=3 and tuple(cards[i][p] for p,i in zip(seq,h[:3]+h[4:]))==signatures[3]
    print('PASS two changes can hide an intervening 22A press')
    return seq
if __name__=='__main__':certify()
