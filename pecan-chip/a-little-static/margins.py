"""Integer decision intervals, full placement search and separate noise model."""
from itertools import combinations,permutations
from collections import Counter
from math import erfc, sqrt, log1p, exp, expm1
PROFILES=((4,12,20,28),(3,11,20,28),(3,9,22,28))
LABELS=['A0','A1','B0','B1']

def classify(c,q):
    if not 0<=q<=31:raise ValueError(q)
    return next((i for i,x in enumerate(c) if abs(q-x)<=2),None)

def table(c):
    # Each cell is the closest signed perturbation from the row's
    # actual level into the column's required acceptance window.
    windows=[[q for q in range(32) if classify(c,q)==i] for i in range(4)]
    assert all(len(w)==5 for w in windows)
    return [[min((q-x for q in w),key=abs) for w in windows] for x in c]

def gaps(c):
    return (min(abs(c[i]-c[i+1]) for i in (0,2))-2,
            min(abs(c[i]-c[j]) for i in (0,1) for j in (2,3))-2,
            min(abs(c[i]-c[i+2]) for i in (0,1))-2)

def search():
    groups=Counter()
    for ordered in combinations(range(3,29),4):
        if any(y-x<6 for x,y in zip(ordered,ordered[1:])):continue
        for c in permutations(ordered):
            a,b,s=gaps(c)
            groups[a,b]+=1
    frontier=sorted([list(x) for x in groups if not any(y!=x and y[0]>=x[0] and y[1]>=x[1] for y in groups)])
    assert sum(groups.values())==7920 and max(b for a,b in groups)==11
    assert max(b for a,b in groups if a>=6)==7
    return dict(labelings=sum(groups.values()),frontier=frontier,groups=[[a,b,n] for (a,b),n in sorted(groups.items())])

def normal_interval(d,sigma):
    """For centered Gaussian perturbations in code steps, then round and clip.
    The target is a full five-code interval centered d units away.
    """
    d=abs(d)
    if sigma==0:return float(d==0)
    if d==0:return 1-erfc(2.5/(sqrt(2)*sigma))
    return (erfc((d-2.5)/(sqrt(2)*sigma))-erfc((d+2.5)/(sqrt(2)*sigma)))/2

def stochastic(c,sigma):
    # 33 ticks times five lanes. Status, phase and reference stay ideal.
    tail=erfc(2.5/(sqrt(2)*sigma)) if sigma else 0.
    lp=log1p(-tail)
    cross=min(abs(x-y) for x in c[:2] for y in c[2:])
    wrong=normal_interval(cross,sigma)
    return dict(sigma=sigma,miss_one=tail,refuse_iid=-expm1(165*lp),pass_iid=exp(165*lp),
        pass_common=1-tail,hidden_one=wrong,hidden_frame=wrong*exp(164*lp))

def summary():
    out={'search':search(),'profiles':[]}
    for c in PROFILES:
        m=table(c)
        for i,j in permutations(range(4),2):
            assert abs(m[i][j])==abs(c[i]-c[j])-2
        out['profiles'].append(dict(centers=list(c),matrix=m,gaps=list(gaps(c)),
            noise=[stochastic(c,k/20) for k in range(81)]))
    return out
if __name__=='__main__':
    obj=summary()
    print('feasible',obj['search']['labelings'],'frontier',obj['search']['frontier'])
    for r in obj['profiles']:
        print(r['centers'],r['gaps'],r['matrix'])
    for sigma in (0.5,0.75,1,1.5,2):
        print(stochastic(PROFILES[0],sigma))
