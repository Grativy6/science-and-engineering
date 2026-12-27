"""Close under all consultations and one announced or unannounced delivery."""
import hashlib
import json
import struct
import sys
from harvest import (HERE, INITIAL, ANSWERS, OLD, NOW, HOLD, changing_witness,
                     deliver, partition, require)

sys.path.insert(0, str(HERE.parent/"the-second-answer"))
from closure import oracle


def check():
    # Generate the full index in a separate order from harvest.py and bind
    # its answers to the Lending Library reference via the previous replay.
    reference = oracle()
    unique = {}
    for add in range(4):
        for k in range(1,8):
            for n in range(253):
                w = (7*n+k-1)*4+add
                unique[w] = (n,n+add,reference[7*(n+add)+k-1])
    require(len(unique)==len(ANSWERS)==7084, "world count")
    require(all(unique[i]==(OLD[i],NOW[i],ANSWERS[i]) for i in range(7084)), "recipes")
    require(set(INITIAL)=={i for i in unique if unique[i][0]==unique[i][1]}, "prior")
    ids,queue = {INITIAL:1},[INITIAL]
    edge_hash = hashlib.sha256()
    def connect(i,q,key,s):
        j = ids.get(s)
        if j is None:
            j = len(queue)+1
            ids[s]=j
            queue.append(s)
        edge_hash.update(struct.pack("<IBiI",i,q,key,j))

    trials = held = shown = rows = clear_edges = hold_edges = arrivals = 0
    pre = repairs = unique_old = lost = old_only_rows = cnt_arrivals = 0
    min_old = min_now = 256
    for i,state in enumerate(queue,1):
        require(ids[state]==i and tuple(sorted(set(state)))==state, "state key")
        if not state[0]%4:
            pre += 1
            for tag in (1,2,3,0):
                child = deliver(state,tag or None)
                require(len(child)==len(state)*(1 if tag else 3) and
                        all((x-x%4) in parent and (x%4==tag if tag else x%4>0)
                            for parent in (set(state),) for x in child), "delivery completeness")
                require(len({OLD[x] for x in child})>=2 and len({NOW[x] for x in child})>=2,"update")
                connect(i,7,tag,child)
                arrivals += 1
                cnt_arrivals += len(child)
        else:
            require(all(w%4 for w in state), "phase")
        for q in range(7):
            rows += 1
            transitions = partition(state,q)
            # Oracle uses bit sets rather than scanning for two distinct entries.
            cells = {}
            for w in state:
                n,v,words = unique[w]
                key = words[q]
                if key not in cells:cells[key]=[0,0,[]]
                row=cells[key]
                row[0] |= 1<<n
                row[1] |= 1<<v
                row[2].append(w)
            blocked = set()
            a=b=0
            for key,(x,y,g) in cells.items():
                if x.bit_count()<2 or y.bit_count()<2:
                    blocked.add(key)
                    a|=x
                    b|=y
                    if y.bit_count()>=2:
                        unique_old+=1
            if blocked and min(a.bit_count(),b.bit_count())<2:
                blocked.add(min(cells.keys()-blocked))
                repairs+=1
            clear = cells.keys()-blocked
            require(set(transitions)==clear|({HOLD} if blocked else set()), "wrong response classes")
            # Explicitly run the current-only policy solely on rows where the two
            # dates need not agree. Count raw answers that it would actually release.
            if state[0]%4 and any(x.bit_count()==1 and y.bit_count()>1 for x,y,_ in cells.values()):
                naive = partition(state,q,True)
                for key,g in naive.items():
                    if key!=HOLD and cells[key][0].bit_count()==1:
                        lost+=len(g)
                        old_only_rows+=1
            for key in sorted(transitions):
                group=transitions[key]
                if key==HOLD:
                    expected=sorted(w for k in blocked for w in cells[k][2])
                    held+=len(group)
                    hold_edges+=1
                else:
                    expected=cells[key][2]
                    shown+=len(group)
                    clear_edges+=1
                require(tuple(expected)==group,"public preimage")
                counts_then=len({OLD[w] for w in group})
                counts_now=len({NOW[w] for w in group})
                require(min(counts_then,counts_now)>=2, "disclosure")
                min_old=min(min_old,counts_then)
                min_now=min(min_now,counts_now)
                connect(i,q,key,group)
            trials+=len(state)
    require(len(ids)==len(queue) and held+shown==trials==7*sum(map(len,queue)), "trials")
    require(lost>0 and rows==7*len(ids) and arrivals==4*pre and cnt_arrivals>0, "coverage")
    a,b=changing_witness(),changing_witness(2)
    require(a["first"]==769 and a["before"]==[5,8,11,14,17,20],"first reply")
    require(a["current_only"]==6 and a["current_only_support"]==([17],[18,19,20]),"past exposure")
    require(a["guarded"]==b["guarded"]==b["current_only"]==HOLD, "saved")
    stats=dict(states=len(ids),pre=pre,post=len(ids)-pre,rows=rows,trials=trials,
               released=shown,held=held,exact_edges=clear_edges,hold_edges=hold_edges,
               repairs=repairs,delivery_edges=arrivals,delivery_memberships=cnt_arrivals,
               smallest_old=min_old,smallest_new=min_now,raw_past_only=unique_old,
               flawed_releases=old_only_rows,flawed_input_cases=lost,edge_stream=edge_hash.hexdigest())
    print("PASS closure and earlier arithmetic",stats,flush=True)
    return dict(stats=stats,unknown=a,announced=b)


if __name__=="__main__":
    report=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(report,f,indent=1)
