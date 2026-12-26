"""Deterministic archive checks, using a different computation for the 4 answers."""
import itertools
import tempfile
from pathlib import Path
from contextlib import closing
from lineage import (CAN,Cinder,ORDER,Journal,ROOT,body,digest,load,need,train,validate,verify_path)
from port import attested,present,read_sessions
from identity import match


def audit(tmp):
    pin,steps=load()
    records=validate(pin,steps)
    anchors,packets=read_sessions()
    need(set(ORDER)==set(packets) and len(anchors["sessions"])==9,"deck")
    # Derive the entire teaching tree from the two truth conditions.
    # At (u,v) A is mistaken iff v<=1. B is mistaken iff u+v<=1.
    todo=[("",1,-1)]
    visits={}
    while todo:
        path,u,v=todo.pop()
        need(len(path)<=3 and path not in visits,"termination")
        visits[path]=[u,v,-1]
        if v<=1: todo.append((path+"A",u,v+1))
        if u+v<=1: todo.append((path+"B",u+1,v+1))
    need(set(visits)==set(ORDER),"coverage")
    data={}
    old=[]
    for path in ORDER:
        model=Cinder()
        for cue in path: model.learn(cue)
        r=records[path]
        need(visits[path]==model.model["readout"]==r["readout"],"actual update")
        need(r["answers"]==model.predict() and r["answers"][::2]=="01","protected responses")
        need(digest(model.raw)==r["after"],"measured model")
        need(attested(pin,steps,anchors,path,packets[path])==steps[path]["stamp_id"],"live path")
        if match(packets[path],anchors)[0] is not None: old.append(path)
        data[path]=model.raw
    need(old==[""],"static enrollment must not silently expand")
    need(data[""]==ROOT and data["AB"]==data["BA"] and data["ABA"]==data["BAA"],"joins")
    need(len(set(data.values()))==7 and len(set(r["answers"] for r in records.values()))==3,
         "distinct counts")
    need(len(set(x["stamp_id"] for x in steps.values()))==9,"separate records")
    print("PASS 9 histories, 7 byte images, 3 answer patterns, 36 questions. Original verifier accepted root only.")
    valid=swaps=0
    for a,b in itertools.product(ORDER,repeat=2):
        try:
            attested(pin,steps,anchors,a,packets[b])
        except ValueError:
            need(a!=b,"lost own request")
            swaps+=1
        else:
            need(a==b,"misassigned request")
            valid+=1
    need((valid,swaps)==(9,72),"cross-check")
    # Reassemble from completely genuine proposals, including a weight-identical parent.
    for wrong in [("","A","BA"),("","B","AB"),("","A","AB","BAA"),("","B","BA","ABA")]:
        try:
            verify_path(pin,[steps[x] for x in wrong])
        except ValueError:
            continue
        raise ArithmeticError("parent record substitution")
    print("PASS 81 path/request pairs and 4 substitutions of valid parent records.")
    # Try every proposed edge while holding every possible current head, both
    # without a grant and with one. Roll the transaction back between probes.
    ok=0
    with closing(Journal(tmp/"grid.db",pin,steps)) as db:
        for current in ORDER:
            for grant,step in itertools.product(range(3),ORDER[1:]):
                db.db.execute("BEGIN")
                before=db.state()
                for n in range(1,len(current)+1):
                    need(db.adopt(current[:n]),"prepare")
                if grant: need(db.panel(current),"independent grant")
                if grant==2: need(db.claim(current),"prior use")
                changed=db.adopt(step)
                expected=current==step[:-1]
                need(changed==expected and db.state()==((step,0) if expected else (current,grant)),"edge")
                db.db.rollback()
                need(db.state()==before==("",0),"rollback")
                ok+=int(changed)
    need(ok==24,"current parent")
    print("PASS 216 adoption cases, 24 accepted. All accepted moves cleared the grant.")
    # Try every path in isolation, and all nine request identities at each tip.
    outcomes=0
    for ix,path in enumerate(ORDER):
        file=tmp/("case"+str(ix)+".db")
        with closing(Journal(file,pin,steps)) as db:
            for n in range(1,len(path)+1): need(db.adopt(path[:n]),"ancestry")
            need(not present(db,anchors,path,packets[path]),"missing grant")
            need(db.panel(path),"panel")
            for other in ORDER:
                if other!=path:
                    need(not present(db,anchors,other,packets[other]),"different branch used permit")
                    outcomes+=1
            need(db.state()==(path,1) and present(db,anchors,path,packets[path]),"one start")
        with closing(Journal(file,pin,steps)) as db:
            need(db.state()==(path,2) and not present(db,anchors,path,packets[path])
                 and not db.panel(path),"no replay on reopen")
    print("PASS 9 grants, 9 starts, 9 missing-grant and",outcomes,"other-head refusals, 9 spent reopens.")
    # Two separate clients both inspect the same parent before writing.
    for first,second in (("A","B"),("B","A")):
        dbfile=tmp/(first+".db")
        with closing(Journal(dbfile,pin,steps)) as a,closing(Journal(dbfile,pin,steps)) as b:
            need(a.state()==b.state()==("",0),"same view")
            need(a.adopt(first) and not b.adopt(second),"stale writer")
            need(b.state()==(first,0),"agreement")
        with closing(Journal(dbfile,pin,steps)) as db:
            db.db.execute("BEGIN")
            need(db.adopt(first+second),"pending")
            # Closing with a pending transaction abandons it.
        with closing(Journal(dbfile,pin,steps)) as db:
            need(db.state()==(first,0),"abandoned update")
    # Separate journals can disagree, even though each passes local verification.
    with closing(Journal(tmp/"A.db",pin,steps)) as a,closing(Journal(tmp/"B.db",pin,steps)) as b:
        need(a.adopt("AB") and b.adopt("BA") and a.state()!=b.state(),"split")
        need(a.panel("AB") and b.panel("BA"),"independent decisions")
        need(not present(a,anchors,"BA",packets["BA"]) and a.state()==("AB",1),"same weights")
        need(present(a,anchors,"AB",packets["AB"]),"right branch")
    print("PASS both writer orders, pending-close recovery and divergent independent journals.")
    need(train(tmp/"self.db",pin,steps)=="AAA","self-selected path")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="learning-") as p:
        audit(Path(p))
