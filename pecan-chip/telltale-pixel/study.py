"""Exact comparisons of seven simulated PECAN frames. No hardware connection."""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
import json
ROOT=Path(__file__).resolve().parent
SIZE=192*128
NAMES=['21A','21B','22A','22B','4294967295A','4294967295B','outside']
ORIGINAL=(0,3,4)
def images():
    if not __debug__:raise RuntimeError('Enable assertions')
    raw=json.loads((ROOT/'frames.json').read_bytes())
    assert list(raw)==NAMES and all(len(x)==SIZE//4 for x in raw.values())
    assert {raw[NAMES[i]] for i in ORIGINAL}==set(json.loads(
        (ROOT.parent/'before-the-tap/evidence.json').read_bytes())['frames'].values())
    return {k:format(int(x,16),'024576b') for k,x in raw.items()}

def classes(cards):
    # Complementary pixels separate exactly the same pairs.
    h=defaultdict(list)
    for idx,row in enumerate(zip(*cards)):
        key=''.join('1' if b!=row[0] else '0' for b in row)
        h[key].append(idx)
    return dict(h)

def taps(cards):
    groups=classes(cards)
    return [at(groups[k]) for k in ('001111','000011','010101') for at in (min,max)]

def optimum(cards):
    groups=classes(cards)
    patterns=[k for k in groups if '1' in k]
    estimates={}
    for n in range(len(patterns)+1):
        for chosen in combinations(patterns,n):
            labels=[tuple(k[i] for k in chosen) for i in range(len(cards))]
            for i,t in enumerate(labels):
                if labels.count(t)==1:estimates.setdefault(i,n)
            if len(set(labels))==len(cards):estimates.setdefault('fixed',n)
    return estimates['fixed'],[estimates[i] for i in range(len(cards))]

def ids(frames,word,available):
    return [i for i,x in enumerate(frames) if all(x[p]==word[p] for p in available)]

def analyze():
    frames=list(images().values())
    six=frames[:6]
    original=[frames[i] for i in ORIGINAL]
    a,b=optimum(original),optimum(six)
    assert a==(2,[1,1,1]) and b==(3,[2,2,3,3,2,2])
    groups=classes(six)
    sizes={k:len(v) for k,v in groups.items()}
    assert sizes=={'000000':23671,'000011':140,'001111':14,'010101':751}
    group0=classes(original)
    assert sum(len(z) for p,z in group0.items() if p=='010')==751
    pts=taps(six)
    assert pts==[9253,10408,9247,10455,13824,16701]
    # These three pairs differ in only one of the three useful classes.
    for (i,j),spots in zip([(0,2),(2,4),(0,1)],[pts[:2],pts[2:4],pts[4:]]):
        diffs=[p for p in range(SIZE) if six[i][p]!=six[j][p]]
        assert [min(diffs),max(diffs)]==spots
    # On a linear, aligned sample stream, any shorter tear lies in some
    # 1155-sample interval. Test all maximal guaranteed intervals.
    limit=min(y-x for x,y in zip(pts[::2],pts[1::2]))
    signatures=[[s[k] for k in pts] for s in six]
    count=0
    for start in range(SIZE-limit+1):
        stay=[j for j,k in enumerate(pts) if not start<=k<start+limit]
        assert len({tuple(r[j] for j in stay) for r in signatures})==6
        count+=1
    erased=range(pts[0],pts[1]+1)
    assert len(erased)==limit+1
    assert all(x==y or k in erased for k,(x,y) in enumerate(zip(six[0],six[2])))
    assert ids(six,six[0],[p for p in pts if p not in erased])==[0,2]
    # Counterfactual controls. The old turn-22 pixel reads the refusal.
    assert ids(original,six[1],[pts[4]])==[1] and ids(six,six[1],pts)==[1]
    # Read the turn from 22A, then the refusal from 21B. Neither frame is 22B.
    split=six[2][:12000]+six[1][12000:]
    assert split==six[3] and split!=six[1] and split!=six[2]
    changed=[j for j,(x,y) in enumerate(zip(frames[6],six[3])) if x!=y]
    assert len(changed)==5 and {k//(192*8) for k in changed}=={14}
    assert ids(six,frames[6],pts)==[3]
    print('PASS original fixed / expected-specific',a,'expanded',b)
    print('PASS all 24576 coordinates partitioned',sizes)
    print('PASS probe indices',pts)
    print('PASS',count,'linear gaps of length',limit,'first destructive gap [9253,10409)')
    print('PASS stale 21B agrees with original isolated 22B pixel')
    print('PASS two-frame splice 22A then 21B equals the whole 22B scan')
    print('PASS changed port differs in five unobserved pixels',changed)
    return dict(spots=pts,changed=changed)
if __name__=='__main__':analyze()
