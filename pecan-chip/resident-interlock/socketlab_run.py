"""Delivery vectors from authenticated statements and an independent seat model."""
from socketlab_history import *
from lampname_root import execute,pins
from itertools import product

F=["run","restore","owner_change","arm","release_req","cancel","offer","history_ok","at_issue",
   "target","identity","source","for_lamp","challenge","returned_turn","observed"]
def words(pins3,packet):
    msg=bytes.fromhex(packet["body"] if "body" in packet else packet["packet"])
    signed=[i+1 for i,key in enumerate(pins3) if verify(key,msg,packet["sig"])]
    role=signed[0] if len(signed)==1 else 0
    n,w,l,x=keys.decode(msg)
    return dict(offer=1,identity=role,source=l,for_lamp=w,returned_turn=n,observed=x)
def scenarios(d):
    t=d["turns"];prior=t[0];new=t[4];cut=t[3]
    pub=[prior["pins"][0],new["pins"][0],prior["pins"][1]]
    def msg(j,slot):
        p=t[j]
        return dict(words(pub,p["packets"][slot]),at_issue=p["epoch"],history_ok=1)
    def control(j):
        return dict(words(pub,d["controls"][t[j]["case"]]),at_issue=0,history_ok=1)
    # A replacement is possible only after verification of an owner
    # instruction against the preceding enrollment and the previous log tip.
    change=next(e for e in d["events"] if e["body"]["kind"]=="replace")
    permitted=int(verify(d["anchor"]["owner"],DOMAIN+canonical(change["body"]),change["signature"]))
    lamp_attempt=int(verify(pub[1],DOMAIN+canonical(change["body"]),change["signature"]))
    need(permitted and not lamp_attempt,"role")
    swap=dict(owner_change=permitted)
    def boot(v):return dict(run=0,restore=v)
    def open_turn(j):
        r=t[j];w=r["target"]
        return [dict(arm=1,target=w,challenge=int(r["nonce"],16)),dict(release_req=1,target=w)]
    for i,r in enumerate(t):
        if i==3:continue
        yield "turn"+str(i),[boot(r["epoch"]),*open_turn(i),*[msg(i,m) for m in r["packets"]]]
    # A real old blink and two genuine signatures over the same bytes.
    yield "historical",[boot(0),msg(0,1),swap,msg(0,1),control(0),msg(0,2)]
    yield "partial",[boot(0),*open_turn(3),msg(3,2),dict(control(3),**swap),control(3),msg(3,2)]
    yield "new_first",[boot(1),*open_turn(4),msg(0,1),control(0),msg(4,2),msg(4,1),msg(4,1)]
    yield "relay",[boot(0),*open_turn(0),msg(0,2),control(0),msg(0,1)]
    yield "self",[boot(0),dict(owner_change=lamp_attempt),*open_turn(0),control(0),msg(0,1),msg(0,2)]
    yield "power",[boot(0),*open_turn(3),msg(3,2),swap,boot(1),control(3),*open_turn(4),msg(4,1),msg(4,2)]
    yield "same_edge",[boot(0),*open_turn(0),msg(0,2),dict(msg(0,1),**swap),msg(0,1)]
    yield "repeat_change",[boot(0),swap,swap,boot(1),swap,msg(0,1)]
    yield "cancel",[boot(1),*open_turn(4),msg(4,1),dict(msg(4,2),cancel=1),msg(4,2)]
    # Synthetic boundary grid over outputs of the external verifier.
    for v,pin,identity,source,active,rotate,stop,wrong in product((0,1),(0,1),range(4),(1,2),(0,1),(0,1),(0,1),(0,1)):
        j=4 if v else 0
        packet=dict(offer=1,identity=identity,source=source,for_lamp=1,at_issue=pin,
          history_ok=active,owner_change=rotate,cancel=stop,returned_turn=int(t[j]["nonce"],16)^wrong,observed=9)
        yield "boundary-"+str((v,pin,identity,source,active,rotate,stop,wrong)),[boot(v),*open_turn(j),packet]
def schedule(d):
    cases={};lines=[]
    for i,(name,seq) in enumerate(scenarios(d)):
        lines.append(f"{i} {len(seq)}")
        roster=None;pending=None;hits={};closed=True;expected=[]
        for cmd in seq:
            m=dict.fromkeys(F,0);m.update(run=1);m.update(cmd)
            lines.append(" ".join(format(m[k],"x" if k in F[-3:] else "d") for k in F))
            before=roster;active=m["run"]
            if not active:roster=m["restore"];closed=True;pending=None;hits={}
            slot=m["source"];signer=m["identity"]
            move=active and not roster and m["owner_change"]
            approved=lambda epoch:(slot==1 and signer==1+epoch) or (slot==2 and signer==3)
            past=m["history_ok"] and approved(m["at_issue"])
            live=active and not move and approved(roster)
            take=0
            if move:roster=1;closed=True
            if active and not move and len(hits)<2:
                if m["cancel"]:closed=True
                elif m["arm"]:
                    pending=(m["target"],m["challenge"]);closed=True
                elif m["release_req"]:
                    closed=not pending or pending[0]!=m["target"]
                elif live and m["offer"] and not closed and slot not in hits:
                    if pending==(m["for_lamp"],m["returned_turn"]):
                        hits[slot]=m["observed"];take=1
            done=len(hits)==2
            match=done and hits[pending[0]]==9 and hits[3-pending[0]]==0
            expected.append(list(map(int,[past,live,move,take,roster,sum(hits),hits.get(1,0),hits.get(2,0),done,match])))
        cases[name]=expected
    return cases,"\n".join(lines)+"\n"
def score(raw,tests):
    cases=list(tests);trace={k:[] for k in cases};count=0
    for ln in raw.splitlines():
        if ln.startswith("obs "):
            i,j,*v=map(int,ln.split()[1:]);name=cases[i]
            need(j==len(trace[name]) and v==tests[name][j],(name,j,v,tests[name][j]))
            trace[name].append(v)
        if ln.startswith("PASS "):count=int(ln.split()[1])
    need(trace==tests and count==len(tests),"coverage")
    for k in ("partial","same_edge","cancel"):need(not trace[k][-1][-2],k)
    for k in ("new_first","power","relay","self"):need(trace[k][-1][-1],k)
    need(trace["historical"][3][:2]==[1,0] and trace["historical"][4][:2]==[0,1],"old versus current")
    return dict(tests=count,edges=sum(map(len,tests.values())),grid=sum(k.startswith("boundary") for k in tests))
def run(out,base):
    out.mkdir();d=prove(base/"ledger");tests,vec=schedule(d)
    with tempfile.TemporaryDirectory(prefix="socket-") as td:
        work=Path(td);files=["lampname.sv","socketlab.sv","socketlab_trial.sv"]
        for n in files:(work/n).write_bytes((HERE/n).read_bytes())
        (work/"cases.txt").write_text(vec)
        execute(work,"iverilog","-g2012","-s","socket_trial","-o","sim",*files)
        raw=execute(work,"vvp","sim");(out/"output.txt").write_text(raw)
        stats=score(raw,tests)
        save(out/"counts.json",dict(inputs=pins(work,files+["cases.txt"]),trace=digest(raw),stats=stats))
        print("PASS",stats)
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),ROOT)
