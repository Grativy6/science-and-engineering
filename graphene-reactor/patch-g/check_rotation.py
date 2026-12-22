"""Split a Forge patch, and check the 300-degree comparisons. Standard library, Python 3.9+."""
from fractions import Fraction as F
from math import comb, log

def require(value, name):
    if not value:
        raise ArithmeticError(name)

def prefix_peak(word, q):
    return sum(d*q**i for i,d in enumerate(word))

def window(start, stop, center, width, turn):
    return sum(max(0,min(stop,c+width//2)-max(start,c-width//2))
               for c in (center-turn,center,center+turn))

def experiment(step,split):
    # 24 fifteen-degree cells beginning at the original left edge of A.
    # Intensities are per original 30-degree patch, also after splitting.
    rows=[]
    for h in range(24):
        hits=[int(window(h-1,h,(2*step*t)%24,20,24)) for t in range(12)]
        require(sum(hits)==10,'each half gets 10 full hits')
        rows.append(tuple(reversed(hits)))
    if split:
        return rows
    return [tuple(F(a+b,2) for a,b in zip(l,r)) for l,r in zip(rows[::2],rows[1::2])]

def transform(d):
    # Coefficients of (1+x)^n D(x/(1+x)) for a coefficient vector in ascending order.
    n=len(d)-1
    return [sum(d[i]*comb(n-i,j-i) for i in range(j+1)) for j in range(n+1)]

def diff(a,b):
    return tuple(x-y for x,y in zip(a,b))

def dominates(a,b):
    return all(x>=0 for x in transform(diff(a,b)))

def peak_word(rows):
    proposal=max(rows)
    require(all(dominates(proposal,r) for r in rows),'peak comparison')
    return proposal

def shifted(coeff,j,n):
    return tuple([0]*j+coeff+[0]*(n-j-len(coeff)))

def check_split():
    q=2**(-1/3)
    for split in (False,True):
        words={s:peak_word(experiment(s,split)) for s in (1,2,5,7,10,11)}
        for s in (1,2,5):
            require(words[s]==words[12-s],'mirror pair')
            print('Half' if split else 'Full',s*30,format(prefix_peak(words[s],q)/10,'.9f'))
        if split:
            require(diff(words[5],words[2])==shifted([1,-1],5,12),'fine gap')
            require(dominates(words[1],words[2]) and words[1]!=words[2],'fine 30 loses')
        else:
            require(diff(words[2],words[5])==shifted([F(1,2),-1,F(1,2)],4,12),'coarse gap')
            require(dominates(words[1],words[5]) and words[1]!=words[5],'coarse 30 loses')
        for s in (2,5):
            require(experiment(s,split)[12 if split and s==2 else 13 if split else 6]==words[s],'G witness')

def rows(n,w,k):
    # N sector centers, N pulses, integer advance, w sectors wide. Entries are
    # doubled overlap in sector units. Divide by 2w to recover the heat index.
    def hit(i):
        d=min(i%n,(-i)%n)
        return min(2,max(0,w+1-2*d))
    return [tuple(hit(i+j*k) for j in range(n)) for i in range(n)]

def candidates(n,w):
    ans={}
    for k in range(1,n//2+1):
        a=rows(n,w,k)
        if all(sum(v)==2*w for v in a):ans[k]=peak_word(a)
    return ans

def check_24():
    peaks=candidates(24,20)
    require(sorted(peaks)==[1,2,4,5,7,10,11],'24-sector feasibility')
    for k,r in peaks.items():
        if k not in (4,5):require(dominates(r,peaks[4]) and r!=peaks[4],'24-sector alternatives')
    d=diff(peaks[4],peaks[5])
    # The sign changes of the transformed polynomial bound its positive roots.
    nz=[i for i in transform(d) if i]
    require(sum(u*v<0 for u,v in zip(nz,nz[1:]))==1,'one sign change')
    a,b=F(1,2),F(3,5)
    require(prefix_peak(d,a)>0>prefix_peak(d,b),'root bracket')
    for _ in range(50):
        c=(a+b)/2
        if prefix_peak(d,c)>0:a=c
        else:b=c
    print('24 sectors, 24 pulses. Crossover q and h:',float(c),-log(2)/log(float(c)))
    for h in (1,3):
        q=2**(-1/h)
        print('24 sectors, 24 pulses, h =',h, {15*k:round(prefix_peak(peaks[k],q)/40,9) for k in (4,5)})

def check_family():
    # Spot checks of the infinite family proved separately.
    for n in range(4,45,2):
        total=2*n; w=total-2
        a,b=(peak_word(rows(total,w,k)) for k in (2,n-1))
        require(diff(a,b)==shifted([1,-2,1],n-2,total),'family gap')
    print('Family spot checks passed for N = 8,12,...,88.')

if __name__=='__main__':
    check_split()
    check_24()
    check_family()
    print('All checks passed.')
