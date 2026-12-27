"""Independent enumerations and directed regressions for the clocked gate."""
from device import *
import random

def all_open(values=VALUES):
    return [(v+1)|(scope<<10) for v,scope in zip(values,TYPES)]

def control(words,events):
    image,pins=run(words,events)
    need(not emissions(pins),("unexpected release",pins))
    return image,pins

def sweep(tmp):
    full=all_open();base=initial()
    answers=[];counts=[]
    for j in range(6):
        allowed=[]
        for m in range(1024):
            image=[w if m>>i&1 else w & ~(1<<(10+j)) for i,w in enumerate(full)]
            allowed.append(int(checkout(image,j)!=None))
        need(sum(allowed)==1<<(10-len(READS[j])),"coverage")
        counts.append(sum(allowed))
        answers.append("".join(map(str,allowed)))
    print("PASS 6144 access combinations",counts,flush=True)

    # Exercise all coded 10-bit replacement values, including ignored
    # application value pins for slot zero. Every replacement starts closed.
    writes=masks=0
    for i,(lo,hi) in enumerate(RANGES):
        for v in range(1024):
            cap=v%8
            image,pins=control(full,edit(i,3,value=v,cap=cap))
            desired=full.copy()
            actual=cap if i==0 else v
            if lo<=actual<=hi:desired[i]=actual+1
            need(image==desired,("type",i,v))
            writes+=1
        for mask in range(64):
            for w in (full,[0]*10):
                image,_=control(w,policy(i,mask))
                target=w.copy()
                if not (mask&~TYPES[i]) and w[i]:target[i]=(w[i]&1023)|(mask<<10)
                need(image==target,"owner rights")
                masks+=1
        erased,_=control(full,edit(i,5))
        need(erased[i]==0 and erased[:i]+erased[i+1:]==full[:i]+full[i+1:],"forget")
    for i in range(10,16):
        for op in (3,4,5):need(control(full,edit(i,op,4,63,7))[0]==full,"bad id")
    need((writes,masks)==(10240,1280),"authoring")
    print("PASS codes and masks",writes,masks,flush=True)

    # Cross-check varying sizes, zero, maxima and exact divisibility.
    rng=random.Random(26122026)
    vectors=[]
    for extremes in range(1024):
        vectors.append([pair[(extremes>>i)&1] for i,pair in enumerate(RANGES)])
    for _ in range(512):
        vectors.append([rng.randint(lo,hi) for lo,hi in RANGES])
    for v in vectors:
        for j in range(6):checkout(all_open(v),j)
    numeric=len(vectors)*6
    need(numeric==9216,"numbers")
    # Declared use never grants access to another destination or another job.
    mismatches=revokes=cuts=stops=0
    for j in range(8):
        for t in range(8):
            if j==t and j<6:continue
            control(full,[issue(j),accept(t),0,0,0])
            mismatches+=1
    for j in range(6):
        image,pins=run(full,[issue(j),issue((j+1)%6),accept(j),0,0,0])
        need(emissions(pins)==[(4,1<<j,expected(full,j))],"retarget")
        control(full,[issue(j),cmd(panel=2),0,accept(j),0,0])
        control(full,[issue(j),accept(j)]+[accept(j)]*4+[cmd(stop=1),0,0])
        for i in READS[j]:
            for offset in range(3):
                revoke=policy(i,TYPES[i] & ~(1<<j))
                restore=policy(i,TYPES[i])
                motion=[issue(j),accept(j),0][:offset+1]
                end,pins=control(full,motion+revoke+restore+[accept(j),0,0,0])
                need(end==full,"restored")
                need(checkout(end,j)==expected(full,j),"needs new request")
                # Forget and put back the very same bytes. Old confirmation is dead.
                end,_=control(full,motion+edit(i,5)+replace(i,VALUES[i])+restore+[accept(j),0,0,0])
                need(end==full,"restored fact")
                revokes+=2
        for k in range(5):
            # Cut just before and after each step. An old confirmation held
            # over the reset never authorizes the next transaction.
            path=ask(j)[:k]+[RESET,accept(j),accept(j),0,accept(j),0,0,0]
            image,pins=run(full,path)
            need(image==full and len(emissions(pins))==int(k>=4),"power boundary")
            cuts+=1
        for k in range(4):
            seq=ask(j);seq[k]|=2;control(full,seq)
            stops+=1
    # Edit survival before/after commit, including delayed acknowledgment.
    for i in range(10):
        for op in (3,4,5):
            for delay in (0,1,5):
                start=edit(i,op,value=1,cap=1,permissions=0)[0]
                motion=[start]+[cmd(stall=1)]*delay+[0,0,0]
                for cut in range(len(motion)+1):
                    end,pins=control(full,motion[:cut]+[RESET,start,start,0])
                    desired=full.copy()
                    if cut>=delay+2:desired[i]={3:2,4:full[i]&1023,5:0}[op]
                    need(end==desired,("write cut",i,op,delay,cut))
                    cuts+=1
        image,bad=control(full,[edit(i,5)[0],cmd(drop=1),0,0]+ask(0))
        need((bad[-1]>>48)&1 and image==full,"lost write")
    # Clean demonstration rows and the stale cached result control.
    retry=policy(0,TYPES[0] & ~8)
    paths={}
    for name,w,seq in [
        ("pack",base,ask(0)),("missing",base,ask(3)),("allowed",full,ask(3)),
        ("late",full,[issue(3),accept(3),0]+retry),
        ("stale",base,policy(0,15)+[accept(3),0,0,0]),
        ("reopen",base,policy(0,15)+ask(3))]:
        end,pins=run(w,seq)
        need(len(emissions(pins))==int(name in ("pack","allowed","reopen")),name)
        paths[name]=summary(pins)
    cached=checkout(full,3)
    end,_=control(full,retry)
    need(cached==(2,3) and checkout(end,3)==None,"cached control")
    need(counts==[256,128,64,16,256,64] and
         (mismatches,revokes,cuts,stops)==(58,126,660,24),
         ("final sweep",counts,mismatches,revokes,cuts,stops))
    print("PASS varied quantities, mismatches, revokes, cuts and stops",numeric,mismatches,revokes,cuts,stops)
    return dict(pass_table=answers,counts=counts,edits=[writes,masks],varied=numeric,
                control=[mismatches,revokes,cuts,stops],paths=paths,cached=cached,
                examples=[checkout(full,i) for i in range(6)],names=LABELS,tools=TOOLS,
                values=VALUES,permitted=TYPES,reads=READS,initial=base)
if __name__=="__main__":main(sweep)
