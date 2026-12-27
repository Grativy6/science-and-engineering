"""Check every candidate by ordinary integer counts and a second residue calculation."""
from math import lcm
from collections import Counter
import sys,json
from limits import layout

def require(ok,msg):
    if not ok:
        raise ArithmeticError(msg)


def stripe(w,r,h,ks,seven):
    # Build periodic predicates by residue, without reusing the RTL bit order.
    rows=range(max(0,(h+11-r)//12))
    left=set()
    right=set()
    multiplicity=[0]*len(rows)
    for k in ks:
        for t in range(k):
            rem=(r+12*t)%k
            for j in range(t,len(rows),k):
                if rem==0:left.add(j)
                if (rem+w)%k==0:right.add(j)
                multiplicity[j]+=w//k+int((-rem)%k<=w%k)
    return (256-w)*sum(multiplicity[j] for j in left & right if not
                       (seven and w>6 and (r or j) and (r+12*j+w)%7))


def shapes(bits):
    import itertools
    result=[]
    for w in range(1,7):
        raw=sorted(x for n in range(w+1) for x in itertools.combinations(range(1,w+1),n))
        # Original preorder. Prune only impossible slopes.
        kept=[s for s in raw if not (s and s[0]==1 and s!=tuple(range(1,len(s)+1)))
              and not (s[:2]==(2,3) and s!=tuple(range(2,len(s)+2)))
              and not (len(s)>1 and s[0]==2 and s[1]>4)]
        count=sum(6*(1 if not s or (bits==32 and s[:2]==(1,2)) else 7-s[0]) for s in kept)
        require(count<=(729 if bits==32 else 786),"narrow")
        for slope in range(1,7):
            def valid(s):
                jumps=[slope]+[b-a for a,b in zip((0,)+s,s)]
                return all(x>=y for x,y in zip(jumps,jumps[1:]))
            def offsets(s):
                # The wider format reserves even unattainable positions.
                u=s[0] if s else 0
                y1=u if not u or (bits==32 and len(s)>=2 and s[1]==2*u) else slope
                return range(u,y1+1)
            a=[(s,y) for s in raw if valid(s) for y in offsets(s)]
            b=[(s,y) for s in kept if valid(s) for y in offsets(s) if
               y<(s[0] if s else 0)+(1 if not s or (bits==32 and s[:2]==(1,2)) else 7-s[0])]
            require(a==b,"lost offset or shape")
        result.append(count)
    return result


def check(bits):
    stats=Counter()
    worst={}
    first=0
    for m in range(1,7):
        full=lcm(*range(m,8))
        for L in range(2*m,full+1,m):
            ks=[k for k in range(m,8) if L%k==0]
            if lcm(*ks)!=L:
                continue
            T=254+m-(L if L!=full else 0)
            seven=bits==32 and m==1 and L%7==0 and L!=420
            def hit(x):
                return any(x%k==0 for k in ks)
            def C(x):
                return sum((x+k-1)//k for k in ks)
            def diagonal(a,b):
                value=N=F=P=Q=0
                last=min(T,b+L-1)
                for g in range(a,last+1):
                    for f,sign in ((g-a,1),(g-b-1,-1)):
                        if 0<=f<L and hit(f):
                            c=C(f)
                            N+=sign;F+=sign*f;P+=sign*c;Q+=sign*f*c
                    if seven and a>6 and g%7:
                        value+=(g<=b)*(256-g)*C(g+1)
                    elif hit(g):
                        value+=(256-g)*(C(g+1)*N-P)+C(g+1)*F-Q
                return value,last-a+1
            a=1
            while a<=min(255,T):
                h=min(L,T-a+1)
                b=min(255,T,a+7424//h-1)
                if seven and a<=6:
                    b=min(b,6)
                if h>60:b=min(b,a+(729-h)//12)
                stats["bands"]+=1
                prefix={a-1:0}
                occupied={}
                for w in range(a,b+1):
                    total=0
                    for f in range(min(L,T-w+1)):
                        stats["candidates"]+=1
                        if not hit(f) or not hit(f+w) or (seven and w>6 and f and (f+w)%7):
                            continue
                        n=sum((f+w)//k-(f-1)//k for k in ks)
                        total+=n*(256-w)
                        occupied[w]=f
                        stats["live"]+=1
                    prefix[w]=prefix[w-1]+total
                count,clocks=diagonal(a,b)
                require(count==prefix[b],("band",m,L,a,b))
                stats["positions"]+=count
                stats["front" if m==1 else "spare"]+=clocks
                if m==1:
                    first+=count
                def tree(left,right,elapsed,splits):
                    nonlocal worst
                    if left==right:
                        stats["all_width_bound"]=max(stats["all_width_bound"],elapsed+min(L,T-left+1))
                        if left in occupied:
                            cost=elapsed+occupied[left]+1
                            if cost>stats["latest"]:
                                stats["latest"]=cost
                                worst=dict(m=m,L=L,a=a,b=b,chosen=left,f=occupied[left],cost=cost,steps=splits)
                        return
                    if h>60:
                        mid=left
                        mass=sum(stripe(left,r,min(L,T-left+1),ks,seven) for r in range(12))
                        cycles=12
                        stats["stripe_decisions"]+=1
                    else:
                        mid=(left+right)//2
                        mass,cycles=diagonal(left,mid)
                        stats["binary_decisions"]+=1
                    require(mass==prefix[mid]-prefix[left-1],("split",left,mid))
                    stats["splits"]+=1
                    stats["empty_halves"]+=int(mass==0)
                    base=dict(left=left,right=right,mid=mid,weight=mass,edges=cycles)
                    tree(left,mid,elapsed+cycles,splits+[dict(base,go="left")])
                    tree(mid+1,right,elapsed+cycles,splits+[dict(base,go="right")])
                tree(a,b,0,[])
                a=b+1
    cuts=layout()[bits-32]
    require(stats["positions"]==(3341834222 if bits==32 else 4547463040),"old positions")
    require(stats["candidates"]==470183 and stats["live"]==(191545 if bits==32 else 247204),"enumeration")
    require(stats["all_width_bound"]<=729,"replay budget")
    print("PASS",bits,stats,flush=True)
    return dict(bits=bits,cuts=cuts,narrow=shapes(bits),stats=stats,worst=worst)

if __name__=="__main__":
    result=[check(b) for b in (32,33)]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
