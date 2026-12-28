"""Human-readable scenarios and independent expectations for one irreversible G1 bank."""
from ink_root import HERE,change,text,need
from ink_codes import SPEC,path
from bell_cases import boot,arm,apply,run,NORMAL
from post_cases import fields
from copy import deepcopy
IN=fields("main_ok present part_valid finish replace arm_key turn button part:2 part_data:2 recipient:2 source:2 target:2 deny:2 contact sensor_ok relay u:3 v:3 owner_live panel_ok sample_ok policy:6 withdraw:6 enrolled:8 helper set_map back work:2 meal:2 cancel_name:2 suggestion:2 pulse:3 readable cmd_ready settle last_set drop lost_ack phantom rollback wrong corrupt:5")
OUTTXT="phase:3 flow:3 ready bound confirm wr seal_done durable storage_stage:4 target_b step:2 show:6 proposal:6 event_out:3 update:19 journal:19 draft:8 raw:W reading:W pending:W program_bit:W"
OUT=[(x.split(":")[0],0 if x.endswith(":W") else int(x.split(":")[1])) if ":" in x else (x,1) for x in OUTTXT.split()]
DEFAULT=dict(NORMAL,present=1,settle=1,readable=1,cmd_ready=1)
def bench():
    s=text(HERE/"ink_trial.sv")
    for tag,parts in (("DRIVE",IN),("SENSE",OUT)):s=change(s,tag,"{"+",".join(k for k,w in parts)+"}")
    return s
def unpack(h,w):
    v=int(h,16);q={}
    for key,n in reversed(OUT):
        n=w if n==0 else n
        q[key]=v&((1<<n)-1);v>>=n
    need(v==0,"wide edge")
    return q
def encode(d):
    packed=0
    for k,w in IN:
        v=d.get(k,DEFAULT.get(k,0))
        need(0<=v<1<<w,k)
        packed=(packed<<w)+v
    return f"{packed:x}"
def order(w,who):
    if w==7:
        from seven_root import words
        return words(who)
    _,_,a,b=next(t for t in SPEC if t[1]==w)
    return path(a if who==1 else b)
def route(who):return 1 if who==1 else 8
def lead(who,held=False):
    events=apply(who,boot()+arm(who)+run()[:6],4,1)
    if held:
        for key,r in events:r["button"]=1
    return events
def block(n,slow=0):
    rows=[("reserve",{})]
    for j in range(n):
        # A command pulse, a later completion, then two quiet samples.
        rows.extend([("backpressure",{"cmd_ready":0}) for _ in range(slow)])
        rows.append(("program",{}))
        rows.extend([("busy",{"settle":0}) for _ in range(slow)])
        rows.append(("ack",{}))
        rows.append(("read 1",{}));rows.append(("read 2",{}))
    rows.extend([("decision",{}),("tail",{}),("end",{})])
    return rows
def hold(who,rows):
    return apply(who,rows,0,7,1)
def first(w,who,slow=0):
    return lead(who)+hold(who,block(len(order(w,who))-1,slow))
def cases(w,fault=0):
    # Expected observation (final bank, number of starts, start mask,
    # first power interruption residue). -1 means no interruption.
    def row(group,name,want,keep=True):return group,name,seq,want,keep
    for who in (1,2):
        mate=3-who;words=order(w,who);final=words[-1];n=len(words)-1;lamp=route(who)
        prefix=lead(who);offset=len(prefix)
        act=first(w,who)
        base=offset+1
        out=offset+4*n+1
        if fault:
            if fault==1:
                # Early return before a physical completion. First write
                # disappears, then a full second approval follows reboot.
                seq=deepcopy(act);seq[offset+1][1]["drop"]=1
                seq=seq[:offset+3]+first(w,mate)
                yield row("fast",str(who),(order(w,mate)[1],2,9,0))
            elif fault==2:
                seq=deepcopy(act);seq[out-3][1]["drop"]=1
                seq[out-2][1]["corrupt"]=final^words[-2]
                yield row("trust",str(who),(words[-2],1,lamp,-1))
            elif fault==3:
                seq=deepcopy(act);seq[base+1][1]["sample_ok"]=0
                yield row("blind",str(who),(final,1,lamp,-1))
            continue
        for slow in (0,1,4):
            seq=first(w,who,slow)
            yield row("delay",f"{who}/{slow}",(final,1,lamp,-1))
        for special in ("veto","pause","wrong","away","other","helper","disconnect","later","no press","held",
                        "no card","stale ack","read gap","no ack","after cut","before cut","retry","rollback","swap","previous"):
            seq=deepcopy(act);want=(final,0,0,-1)
            if special=="veto":seq[out][1]["pulse"]=who
            if special=="pause":seq[base+1][1]["sample_ok"]=0
            if special=="wrong":seq[base+3][1]["wrong"]=1
            if special=="away":seq[base+2][1]["pulse"]=4
            if special=="other":seq[base+1][1]["pulse"]=mate;want=(final,1,lamp,-1)
            if special=="helper":
                for j,(_,r) in enumerate(seq):r["helper"]^=1
                want=(final,1,lamp,-1)
            if special=="disconnect":
                seq[base+1][1].update(present=0,last_set=1)
                want=(words[1],0,0,words[1])
            if special=="later":seq[out+1][1]["pulse"]=who;want=(final,1,lamp,-1)
            if special in ("no press","no card","held"):
                if special=="no press":seq[offset-1][1]["button"]=0
                if special=="no card":seq[offset-1][1]["wrong"]=1
                if special=="held":seq=lead(who,True)+seq[offset:]
                want=(0,0,0,-1)
            if special=="stale ack":
                seq[base:base]=[("old ack",dict(phantom=1)) for _ in range(3)];want=(final,1,lamp,-1)
            if special=="read gap":
                seq[base+3:base+3]=[("unreadable",dict(readable=0)),("repeat read",{})]
                want=(final,1,lamp,-1)
            if special=="no ack":
                seq[base+1][1]["lost_ack"]=1
                seq.extend([("wait",{}) for _ in range(12)])
                want=(words[1],0,0,-1)
            if special in ("after cut","before cut","retry","rollback","previous"):
                stop={"after cut":out+1,"before cut":out,"retry":base,"rollback":out+1,"previous":base}[special]
                other_attempt=first(w,mate)
                if special=="rollback":other_attempt[0][1]["rollback"]=1
                if special=="previous":other_attempt=lead(mate,True)+other_attempt[offset:]
                seq=seq[:stop]+other_attempt
                want={"after cut":(final,1,lamp,final),"before cut":(final,0,0,final),
                      "retry":(order(w,mate)[-1],1,route(mate),0),
                      "rollback":(order(w,mate)[-1],2,9,0),"previous":(0,0,0,0)}[special]
            if special=="swap":
                seq=seq[:base+2]+apply(mate,boot(False)+arm(mate)+run(),4,1)
                want=(words[1],0,0,-1)
            yield row("named",str(who)+"/"+special,want)
        # Cut at every pre-edge boundary through and beyond the registered
        # start. Each possible pending stroke may drain on power loss or vanish.
        for slow in (0,2):
            rows=first(w,who,slow)
            for j in range(1,len(rows)+1):
                finished=sum(k=="ack" for k,r in rows[:j])
                waiting=sum(k=="program" for k,r in rows[:j])-finished
                light=any(k=="decision" for k,r in rows[:j])
                for settle in range(waiting+1):
                    kept=words[finished+settle]
                    for destination in (who,mate):
                        again=first(w,destination)
                        again[0][1]["last_set"]=settle
                        seq=rows[:j]+again
                        want=(kept or order(w,destination)[-1],int(light or not kept),lamp if light else 0 if kept else route(destination),kept)
                        yield row("cut",f"{who}/{slow}/{j}/{settle}/{destination}",want,False)
        for slow in (0,1):
            rows=first(w,who,slow);decision=next(j for j,(k,r) in enumerate(rows) if k=="decision")
            for j in range(offset,decision+1):
                for key,value in (("pulse",who),("pulse",mate),("pulse",3),("pulse",4),("pulse",5),
                                  ("deny",who),("wrong",1),("sample_ok",0)):
                    seq=deepcopy(rows);seq[j][1][key]=value
                    keep=key=="pulse" and value==mate
                    yield row("stop",f"{who}/{slow}/{j}/{key}/{value}",(final,int(keep),lamp if keep else 0,-1),False)
        for pos in range(n):
            seq=deepcopy(act)
            seq[base+4*pos+1][1]["drop"]=1
            yield row("drop",f"{who}/{pos}",(words[pos],0,0,-1))
        for j in range(base,out+1):
            for mask in (1<<z for z in range(w)):
                seq=deepcopy(act);seq[j][1]["corrupt"]=mask
                k=act[j][0]
                i=(j-base)//4
                kept=words[i] if k=="program" else final if k in ("decision","ack") else words[i+1]
                ok=k=="ack"
                yield row("read",f"{who}/{j}/{mask}",(kept,int(ok),lamp if ok else 0,-1),False)
        # A completion without a physical write plus a single lying read.
        for j in (out-2,out-1,out):
            seq=deepcopy(act);seq[out-3][1]["drop"]=1
            seq[j][1]["corrupt"]=final^words[-2]
            yield row("lost_last",f"{who}/{j}",(words[-2],0,0,-1))
def vectors(items):
    lines=[]
    for j,(tag,name,seq,want,keep) in enumerate(items):
        lines.append(f"{j} {len(seq)} {int(keep)}")
        lines.extend(encode(r) for _,r in seq)
    return "\n".join(lines)+"\n"
