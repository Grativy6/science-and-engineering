"""Finite accounting for a private one-use blink slot. No cryptographic claims."""
from itertools import permutations
from collections import Counter
from pathlib import Path
import sys,json
from echo_build import HERE,SHIFT,save,need
ROOT=SHIFT/"ink-01"
SPEC=[("clean",2,(0,),(1,)),("detect",3,(1,0),(2,0)),("attribute",5,(1,2,0),(3,4,0))]
def path(order):
    q=[0]
    for bit in order:
        need(q[-1] & (1<<bit)==0,"double program")
        q.append(q[-1] | (1<<bit))
    return tuple(q)
def masks(n):
    return [0]+[1<<bit for bit in range(n)]
def all_paths(n):
    return [path(perm) for length in range(1,n+1) for perm in permutations(range(n),length)]
def distance(a,b):return (a^b).bit_count()
def exhaustive(n):
    paths=all_paths(n);counts=Counter();best={};terminal=Counter()
    for a in paths:
        for b in paths:
            da,db=a[-1],b[-1]
            cap=min(distance(da,db),da.bit_count(),db.bit_count())
            for d in range(1,cap+1):terminal[d]+=1
            if not cap:continue
            sep=min(min(distance(da,t) for t in b),min(distance(db,t) for t in a))
            for d in range(1,sep+1):
                counts[d]+=1
                k=(max(len(a),len(b))-1,len(a)+len(b)-2)
                if d not in best or k<best[d]:best[d]=k
    return dict(bits=n,orders=len(paths),assignments=len(paths)**2,
        endpoints=[terminal[d] for d in (1,2,3)],usable=[counts[d] for d in (1,2,3)],
        latency=[list(best[d]) if d in best else None for d in (1,2,3)])
def inspect(n,pa,pb,error=True):
    # 0 means no distinguishing event on the bank, including the histories
    # cut before the first write. The observed bits alone cannot claim more.
    source=[("?",0,0)]
    for name,p in (("A",pa),("B",pb)):
        source.extend((name,i,s) for i,s in enumerate(p) if i)
    outcomes=[[] for i in range(1<<n)]
    for name,i,v in source:
        for flip in (masks(n) if error else [0]):
            outcomes[v^flip].append([name,i,v,flip])
    unique=[]
    for histories in outcomes:
        labels={h[0] for h in histories}
        unique.append(next(iter(labels)) if len(labels)==1 and "?" not in labels else "?")
    return outcomes,unique
def design(key,n,a,b):
    pa,pb=path(a),path(b)
    history,unique=inspect(n,pa,pb,key!="clean")
    for name,q in (("A",pa),("B",pb)):
        for flip in (masks(n) if key=="attribute" else [0]):
            need(unique[q[-1]^flip]==name,(key,name,flip))
        if key!="clean":
            need(not ({q[-1]^f for f in masks(n)} & {0}),"spent became fresh")
            seen={i for who,i,v,f in history[q[-1]] if who==name}
            need(len(q)-1 in seen and (len(q)-2 in seen),"completion ambiguous")
    return dict(name=key,bits=n,order=[list(a),list(b)],paths=[list(pa),list(pb)],possibilities=history,attribution="".join(unique))
def audit():
    counts=[exhaustive(n) for n in range(1,6)]
    for i,bound in enumerate((2,3,5)):
        need(next(row["bits"] for row in counts if row["usable"][i])==bound,"minimum")
        need((3*(i+1)+1)//2==bound,"geometric bound")
    records=[design(*z) for z in SPEC]
    weak=inspect(5,path((0,1,2)),path((0,3,4)))[0][3]
    need(["A",3,7,4] in weak and ["B",1,1,2] in weak,weak)
    late=inspect(5,path((1,0,2)),path((3,0,4)))[1]
    need(all(late[i^e]==s for i,s in ((7,"A"),(25,"B")) for e in masks(5)),"second position works too")
    good=records[2];need(good["attribution"][3]=="A","protected order")
    # Try all one-bit error patterns against alternative two-cell designs.
    impossible=inspect(2,path((0,)),path((1,)))[0][0]
    need(["A",1,1,1] in impossible and ["?",0,0,0] in impossible,"fresh collision")
    return dict(counts=counts,protocols=records,common_first_at_3=weak,
        first_cell_collision=impossible,second_position_valid=True)
if __name__=="__main__":
    data=audit()
    if sys.argv[1:]==["--save"]:save(ROOT/"codes.json",data)
    need(json.loads((ROOT/"codes.json").read_bytes())==data,"saved code audit")
    for r in data["counts"]:print(r["bits"],r["assignments"],r["endpoints"],r["usable"],r["latency"])
    print("PASS clean, detection and robust attribution",data["protocols"][2]["attribution"])
