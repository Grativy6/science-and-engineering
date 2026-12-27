"""Cross-check the owner importer against the unchanged predecessor logic."""
import json
from pathlib import Path
import sys
from replay import branches,prepare
from profiles import HERE, require, Policy, native, compile_profile, positions, INITIAL, deliver, partition


def check():
    p=Policy()
    fixed=0
    for i,s in enumerate(p.states[1:],1):
        for q in range(7):
            row=branches(tuple(4*u for u in s),q)
            require(row=={key:tuple(4*u for u in p.states[j]) for key,j in p.rows[i][q].items()},"stored reply")
            fixed+=1
    # Revisit every old two-date response class including the refusal label.
    seen={INITIAL}
    queue=[INITIAL]
    checked=0
    for s in queue:
        def add(t):
            if t not in seen:
                queue.append(t)
                seen.add(t)
        if not s[0]%4:
            for d in (1,2,3,None):add(deliver(s,d))
        for q in range(7):
            prior=partition(s,q)
            require(branches(s,q)==prior,"two-date reply")
            checked+=1
            for child in prior.values():add(child)
    require(fixed==28819 and checked==776251,"history coverage")
    def read(name):
        return json.loads((HERE/(name+".json")).read_bytes())
    old=read("old-pair")
    r=prepare(old)
    require(r["prior_12_bit_record"]==1041 and r["histories"]==2,"shifted pair")
    require(prepare(dict(old,start=18))["prior_12_bit_record"]==1297,"other member")
    uncertain=read("uncertain")
    u=prepare(uncertain)
    require(u["possible_device_states"]==8 and u["histories"]==1792,"missed commit")
    require(u["current_answers"]["Capacity"]=="held","stale capacity")
    missed=prepare(dict(uncertain,events=[["Capacity","missed"],["Packing","held"]]))
    require(missed["histories"]==1792 and missed["possible_device_states"]==7,"missed reply")
    corner=read("two-dates")
    for x,k,d in ((3,6,3),(4,7,2),(4,7,3)):
        t=prepare(dict(corner,start=x,capacity=k,added=d))
        require(t["histories"]==3 and t["current_answers"]["Capacity"]=="held","corner")
    wrong=[dict(old,complete=False),dict(old,start=16),dict(old,events=[["Capacity",0]]),
           dict(corner,added=0),dict(corner,events=corner["events"]+[["arrival",1]]),
           dict(old,events=[["not a question",5]]),dict(uncertain,events=[["Packing",-1]])]
    for bad in wrong:
        try:prepare(bad)
        except ValueError:continue
        raise ValueError("accepted invalid import")
    print("PASS importer",fixed,checked,"prior rows, uncertain and missed writes, shifted pair and corner")
    return dict(fixed=fixed,delivery=checked,rejected=len(wrong),missed=missed,uncertain=u,pair=r)


if __name__=="__main__":
    report=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(report,f,indent=1)
