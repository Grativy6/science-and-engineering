"""Check all phase hits and ordered landings with a direct finite oracle."""
from itertools import combinations
from math import lcm
from hashlib import sha256
from sun import old, need, sources, json, HERE, suite

# Fingerprint reported by Math Workshop for its 720 lists in combination order.
WORKSHOP="e094701db684b86d4cd4809e0b617772492fee8f732a89ac4a5c7b0c4f3bd372"


def all_groups():
    for w in range(1,7):
        for mask in range(1,128):
            K=[k for k in range(1,8) if mask&(1<<(k-1))]
            if len(K)>1:
                yield w,mask,K,min(lcm(*K),255-w+K[0])


def oracle(w,K,f):
    # Enumerate offsets. The two witnesses can share a row only when
    # that row's two adjacent choices contain both endpoints.
    p,q=K[0],K[-1]
    one=(2*q+1-w>4*p-(-f)%p)
    slots={}
    for k in K:
        upper=2*k-1 if one else max(2*k-1,4*k-2*q+w-1)
        slots[k]=[v for v in range(w+1) if v<=upper and (v+f)%k==0]
        if not slots[k]:return False,False,False
    live=any((a!=b or w==a) and 0 in slots[a] and w in slots[b] for a in K for b in K)
    return live,one,all(len(xs)<=2 for xs in slots.values())


def gap(w,K,s,tight):
    gaps=[(-s)%k for k in K]
    right=[(g-w)%k for g,k in zip(gaps,K) if not tight or 2*k>min(w,K[-1])]
    return max(min(gaps),min(right),0,max(gaps)-w)


def landings(w,K,end,passes,tight):
    s=0
    while s<end:
        f=s
        for _ in range(passes):
            d=gap(w,K,f,tight)
            if d==0:break
            f+=d
            if f>=end:break
        if f>=end:return
        yield f
        s=f+1


def check(tmp,style):
    tmp.mkdir()
    src=sources(style,tmp/"src",False)
    files=[f for f in src if f.name in ("skip.sv","format.svh")]
    unit=old.build(tmp,33,"phase_probe",list(map(str,files+[HERE/"phase_probe.sv",HERE/"trace.cpp"])))
    output=old.run(tmp,unit)
    seen=[];cuts=[];emits=0;offset=0
    for line in output.splitlines():
        kind,*data=line.split()
        values=list(map(int,data))
        if kind=="P":
            w,m,f,live,quick,tick=values
            seen.append([w,m,f,live,quick,tick,offset,0])
        elif kind=="E":
            _,size=values
            need(seen and seen[-1][3] and size>0,"ungrounded emission")
            emits+=1;offset+=size;seen[-1][-1]+=size
        elif kind=="R":cuts.append(values)
        elif kind=="T":ticks,handovers,longest=values
        else:raise ValueError(line)
    begin=7433170328-offset
    pass_count=4 if style=="four" else 1
    tight=style!="workshop"
    true_phases={};visited=live_count=zero_count=0
    bounds=[]
    for w,m,K,end in all_groups():
        keep=[]
        for f in range(end):
            if oracle(w,K,f)[0]:keep.append(f)
        true_phases[w,tuple(K)]=keep
        hits=[];prev=None
        for f in landings(w,K,end,pass_count,tight):
            raw=seen[visited];visited+=1
            live,one,small=oracle(w,K,f)
            need(raw[:4]==[w,m,f,int(live)],("phase",raw,w,m,f))
            if live:
                need(bool(raw[4])==(small if tight else one),"packet type")
                hits.append(f);live_count+=1
                if not raw[-1]:zero_count+=1
            else:need(raw[-1]==0,"ineligible")
            if prev and prev[-1] and raw[-1] and f>prev[2]+1:
                bounds.append(dict(w=w,mask=m,ks=K,limit=end,left=prev[2],right=f,skip=f-prev[2]-1,
                                   edge=raw[5],left_id=begin+raw[6]-1,right_id=begin+raw[6]))
            prev=raw
        need(hits==keep,(w,m,"dropped or reordered phase"))
    need(visited==len(seen) and live_count==13710 and cuts,"phase domain")
    digest=sha256()
    for w in range(1,7):
        for n in range(2,8):
            for K in combinations(range(1,8),n):
                digest.update(repr((w,K,true_phases[w,K])).encode())
    need(digest.hexdigest()==WORKSHOP,"workshop phase order")
    witness=max(bounds,key=lambda v:v["skip"])
    print("PASS",style,visited,"visits",live_count,"live",ticks,"ticks",len(cuts),"resets",witness,flush=True)
    return dict(ticks=ticks,visits=visited,live=live_count,empty_after_test=zero_count,emits=emits,
                start=begin,handovers=handovers,max_skip=longest,cuts=cuts,compared=ticks*len(cuts),
                fingerprint=digest.hexdigest(),boundaries=len(bounds),witness=witness)


if __name__=="__main__":
    suite(check)
