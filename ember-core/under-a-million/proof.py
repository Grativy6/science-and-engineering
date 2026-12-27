"""Direct integer check of mass intervals, periodic sums and phase lanes."""
from math import lcm
from collections import Counter
import json,sys


def need(ok,msg):
    if not ok:raise ArithmeticError(msg)


def ceil(n,d):
    return (n+d-1)//d


def anchors():
    result=Counter()
    for mask in range(1,128):
        active=[k for k in range(1,8) if mask & (1<<(k-1))]
        if len(active)<2:continue
        q,p=max(active),min(active)
        L=lcm(*active)
        # Oracle: invert the independently enumerated mass for each capacity.
        grams=[{150*n+40*ceil(n,k):n for n in range(256)} for k in active]
        expected=[]
        for g,y in grams[-1].items():
            if all(g in column for column in grams):
                nums=tuple(col[g] for col in grams)
                if len(set(nums))>1:expected.append((y,nums))
        actual=[]
        result["masks"]+=1;result["mass_trials"]+=256
        for t in range(1,ceil(255,q)+1):
            result["mass_bands"]+=1
            lo,hi=(t-1)*q+1,min(t*q,255)
            shifts=[]
            for k in active:
                step=15*k+4
                d=((q-k)*t+k-1)//step
                shifts.append(d)
                lo=max(lo,k*(t-1)+1+d*step)
                hi=min(hi,k*t+d*step)
            if hi>=lo and max(shifts)>0:
                result["mass_groups"]+=1
                for y in range(lo,hi+1):
                    actual.append((y,tuple(y-4*d for d in shifts)))
            # Independently emit the ordinary 32-bit widths in phase order.
            length=0
            regular=t>=q and q*t<=255
            for phase in range(L):
                counts=[t*k-phase%k for k in active]
                result["align_trials"]+=1
                if regular:
                    need(min(counts)==counts[0] and max(counts)==counts[-1],"endpoints")
                    need(counts[0]<counts[-1]<=255,"legal regular row")
                if min(counts)<max(counts)<=255:
                    length+=(256-max(counts)+min(counts))*len(active)
                    result["align_kept"]+=1
            if regular:
                doubled=len(active)*L*(512-2*t*(q-p)+q-p)
                need(2*length==doubled,"cycle formula")
                result["full_groups"]+=1
                result["full_phases"]+=L
            else:
                result["exception_phases"]+=L
            for n in (1,8):
                result[f"align_ticks_{n}"]+=1 if regular else ceil(L,n)
            result["align_groups_33"]+=1
        need(expected==actual,"mass comparison")
        result["mass_kept"]+=len(actual)
    return result


def spares():
    result=Counter()
    for m in range(1,7):
        mx=lcm(*range(m,8))
        result["period_ticks"]+=1
        for L in range(2*m,mx+1,m):
            result["period_ticks"]+=1
            ks=[k for k in range(m,8) if L%k==0]
            if lcm(*ks)!=L:continue
            result["periods"]+=1
            for w in range(1,256):
                end=min(L,255-w+m)
                if L!=mx:end=min(end,255-w+m-L)
                for n in (1,8):result[f"lane_ticks_{n}"]+=max(1,ceil(end,n))
                if end<=0:break
                # Direct owner counts by reporting residue of every possible stock.
                residue={k:Counter((-i)%k for i in range(w+1)) for k in ks}
                for f in range(end):
                    result["phases"]+=1
                    direct=sum(residue[k][f%k] for k in ks)
                    proposed=sum(w//k+int((-f)%k<=w%k) for k in ks)
                    need(direct==proposed,"slot arithmetic")
                    if any(f%k==0 for k in ks) and any((w+f)%k==0 for k in ks):
                        result["general_kept"]+=1
                        if not(m==1 and w>6 and L%7==0 and L!=420 and f!=0 and (w+f)%7):
                            result["lab_kept"]+=1
    return result


def audit():
    a=anchors();s=spares()
    need(a["mass_trials"]==30720 and a["mass_kept"]==220 and a["align_trials"]==424719,"anchors")
    need(s["phases"]==470183 and s["lab_kept"]==191545 and s["general_kept"]==247204,"spare")
    print("PASS",a,s,flush=True)
    return dict(anchor=a,spare=s)

if __name__=="__main__":
    details=audit()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:json.dump(details,out,indent=1)
