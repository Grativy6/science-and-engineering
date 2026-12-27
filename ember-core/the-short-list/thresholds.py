"""Check the compact geometric shortcuts without looking at any saved word."""
from collections import Counter
from itertools import product
from math import lcm
import json,sys


def need(x,case):
    if not x:
        raise ArithmeticError(case)


def one_crate(ks,w,f,s):
    first={k:(-f)%k for k in ks}
    if w==6:
        return
    bound={k:min(w,2*k-(6 if w==5 else 1)) for k in ks}
    if any(first[k]>bound[k] for k in ks):
        return
    free={k for k in ks if first[k]+k<=bound[k]}
    fixed=set(ks)-free
    if min(first.values())!=0 or not any(first[k]+k*(k in free)==w for k in ks):
        return
    u={k:k-first[k] for k in ks}
    top_fixed=any(first[k]==w for k in fixed)
    bottom=max(min(k for k in ks if first[k]==0),max([u[k] for k in fixed]+[0]))+1
    high=min(min(k+u[k] for k in ks),max([u[k] for k in free if top_fixed or k+first[k]==w]+[0]))
    thresholds={u[k] for k in free if bottom<=u[k]<high}
    excluded=int(top_fixed)+int(bottom<=high)+len(thresholds)
    # Weighted product. The Cartesian oracle below independently tests
    # both common tray counts by substituting every possible small base.
    slots=0
    for left,right in product((False,True),repeat=2):
        ways,value=1,len(ks)
        for k in ks:
            a=left and first[k]==0
            b=right and first[k]+k*(k in free)==w
            if (a and b) or ((a or b) and k in fixed):
                ways=value=0
            elif k in free and not (a or b):
                ways,value=3*ways,3*value+ways
        slots+=value*(-1 if left!=right else 1)
    total=bad=keep=0
    for z in product(*(range(3 if k in free else 1) for k in ks)):
        pairs=[(k,first[k]+k*(i==2),first[k]+k*(i!=0)) for k,i in zip(ks,z)]
        if min(a for k,a,b in pairs)>0 or max(b for k,a,b in pairs)<w:
            continue
        total+=1
        # 14 is sufficient for a single crate at capacity <= 7.
        if any(all((base+x+k-1)//k==trays for k,a,b in pairs for x in (a,b))
               for trays in (1,2) for base in range(1,15)):
            bad+=1
        else:
            keep+=sum(1+int(a!=b) for k,a,b in pairs)
    need((excluded,slots-excluded*len(ks))==(bad,keep),(ks,w,f))
    s.update(groups=1,accepted_groups=int(keep>0),tested=total,removed=bad,retained=total-bad,owners=keep)


def check():
    stats=Counter()
    for w in range(1,7):
        for mask in range(1,128):
            ks=[k for k in range(1,8) if mask & (1<<(k-1))]
            if len(ks)<2:
                continue
            p,q=ks[0],ks[-1]
            limit=min(lcm(*ks),255-w+p)
            stats["phases"]+=limit
            if 2*q+1-w>4*p and (w==6 or (w==5 and p<3)):
                stats["mask_skip"]+=limit
                continue
            f=0
            while f<limit:
                stats["visited"]+=1
                if 2*q+1-w>4*p-(-f)%p:
                    one_crate(ks,w,f,stats)
                jump=max(min(k-f%k for k in ks),min(k-(f+w)%k for k in ks),
                         max(k-f%k-w for k in ks))
                for j in range(f+1,min(f+jump,limit)):
                    need(not (any(j%k==0 for k in ks) and any((j+w)%k==0 for k in ks)
                              and all((-j)%k<=w for k in ks)),("jump",j))
                    stats["jumped"]+=1
                f+=jump
    need(stats["visited"]+stats["jumped"]+stats["mask_skip"]==stats["phases"]==54642,"partition")
    need(stats["tested"]==51154 and stats["retained"]==46672,"fast rows")
    print("PASS",stats)
    return stats


if __name__=="__main__":
    result=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
