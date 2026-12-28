"""Clock the complete PECAN assembly. Faults are applied before the specified slot's sample."""
from rails_root import *
import pilot_run as old
from itertools import product
from collections import Counter
FIELDS=old.FIELDS[:old.FIELDS.index(("direct_link",1))]+[
    ("speed",2),("wire_open",1),("force_mask",2),("force_value",2),("prewire",1),("freeze",1)]
JAMS={"ok":(0,0),"A0":(2,0),"A1":(2,2),"B0":(1,0),"B1":(1,1),"both":(3,2)}
SINGLE=("A0","A1","B0","B1")
STORIES=("clean","stop","both","wrong","open","owner","helper","flash","write","reset","power","boot","before_vote","blip","after")
def fixture():
    s=old.fixture().replace("module pilot_trial","module rails_trial")
    s=change(s,text(HERE/"pilot_fixture.svh"),text(HERE/"rails_fixture.svh"))
    fields=lambda fs:",".join(k if k!="button" else "next_button" for k,_ in fs)+"}=vector;"
    s=change(s,fields(old.FIELDS),fields(FIELDS))
    s=s.replace("first_hi","first_a").replace("first_lo","first_b")
    s=change(s,"if(alarm[0] && first_a","if(alarm[1] && first_a")
    s=change(s,"if(alarm[1] && first_b","if(alarm[0] && first_b")
    s=change(s,"tx_beat=beat && !tx_skip;rx_beat=beat && !rx_skip;","tx_beat=beat && !freeze;rx_beat=beat && !freeze;")
    return change(s,"if(trace && instant>=470)","if(trace && beat && instant>=900 && instant<=940)")
def trial(w,scene,jam="ok",at=920,stop=-1,speed=0):
    base={"owner":"late_owner","helper":"helper","flash":"normal_flash","write":"mid_write",
          "reset":"reset","power":"loss","open":"open"}.get(scene,"clean")
    if scene in ("stop","both","wrong","blip","after"):stop=920
    if scene=="wrong":stop=911
    if scene=="both":jam="both"
    if scene=="boot":jam="A1";at=0
    if scene=="before_vote":jam="B0";at=532
    if scene=="blip":jam="A1"
    if scene=="after":jam="A1";at=921
    mask,value=JAMS[jam]
    _,seq,_=old.trial(w,base)
    for t,e,r in seq:
        force=t>=at and (scene!="blip" or t==at)
        r.update(speed=speed,force_mask=mask if force else 0,force_value=value,
                 prewire=int(scene=="wrong" and t>=911),freeze=int(scene=="halt" and t>920))
        if t==stop:r["drive_tap"]=old.route(3-w)
    key=f"{w}/{scene}"
    if scene in ("edge","halt"):key+=f"/{int(stop==920)}/{jam}/{at}"
    if scene=="travel":key+=f"/{speed}/{jam}/{stop}"
    return dict(w=w,key=key,scene=scene,jam=jam,at=at,stop=stop,speed=speed),seq
def cases():
    for w in (1,2):
        for s in STORIES:yield trial(w,s,speed=0 if s in ("stop","both","blip","after") else 3)
        for v,j in product((-1,920),SINGLE):
            for t in range(900,925):yield trial(w,"edge",j,t,v)
            yield trial(w,"halt",j,920,v)
        for f,j,t in product(range(4),("ok",*SINGLE),range(914,922)):
            yield trial(w,"travel",j,920,t,f)
def vectors(items):
    need(sum(n for _,n in FIELDS)<=192,"width")
    lines=[]
    for i,(_,seq) in enumerate(items):
        lines.append(f"{i} {len(seq)} 1")
        for t,edge,d in seq:
            z=0
            for key,n in FIELDS:
                x=d.get(key,old.DEFAULT.get(key,0))
                need(0<=x<1<<n,(key,x));z=(z<<n)|x
            lines.append(f"{t} {edge} {z:x}")
    return "\n".join(lines)+"\n"
def clamp(code,j):
    m,v=JAMS[j]
    return (code&~m)|v
def parse(s,items,mode):
    stats=Counter();rows={};trace=[];r=None;finished=False
    for ln in s.splitlines():
        tag,*args=ln.split()
        if tag=="PASS":need(int(args[0])==len(items),"count");finished=True
        if tag=="view":
            i,idx,*v=map(int,args)
            need(i==len(rows) and len(v)==len(old.PINS),"trace")
            trace.append(v)
        if tag=="end":
            i,*v=map(int,args);need(i==len(rows) and r is None,"order")
            r=dict(zip(old.COLUMNS,v,strict=True))
        if tag!="line":continue
        i,f,a,b,allow,rx,prior=map(int,args)
        meta,seq=items[i];w=meta["w"];k=meta["key"];scene=meta["scene"];j=meta["jam"]
        stop,t,speed=(meta[x] for x in ("stop","at","speed"))
        need(i==len(rows) and [x[0] for x in trace]==list(range(900,945,5)),k)
        need(r["lit"]==r["rises"]<=1 and r["votes"]<=1,(mode,k,"repeat"))
        if r["lit"]:need(r["start"]==920 and r["bank"]==(15 if w==1 else 113) and r["writes"]==4 and r["vote"]==560,(mode,k,"grant"))
        need([rx,allow,prior]==[trace[4][u] for u in (5,8,9)],k)
        need(all(x[4] in (1,2) for x in trace),(k,"encoder"))
        if scene in ("edge","halt","travel"):
            # Independent ideal transport calculation at the action edge.
            # A changed input needs 3 whole slots on the delayed model.
            arrived=(0 if stop<0 or stop>920 else 3 if stop<=917 else 3^speed)
            before=2^arrived
            expected=clamp(before,j) if t<=920 else before
            need(rx==expected,(mode,k,"pins",rx,expected))
            need(r["writes"]==4 and r["vote"]==560,(mode,k,"precondition"))
            if scene=="travel":
                blink=bool(expected&2) if mode=="late" else expected==2
                if stop<=920 and j!="ok":
                    stats["travel"]+=1;stats["travel_starts"]+=r["lit"]
                    if stop<=917 or speed==0:stats["settled_starts"]+=r["lit"];stats["settled"]+=1
            else:
                changed=clamp(2,j)!=2
                if mode=="plain":disqualified=changed and t<=915
                else:disqualified=t<=(910 if changed else 905)
                blink=not disqualified and (bool(rx&2) if mode=="late" else rx==2)
                if mode!="plain" and scene=="edge":
                    diagnostic=old.high_after(t) if changed else old.low_after(t)
                    need((a,b)==((diagnostic,-1) if j[0]=="A" else (-1,diagnostic)),(k,"probe",a,b,diagnostic))
                    stats["identified"]+=1
                if scene=="halt" and mode!="plain":need(a==b==-1,(k,"missing clocks"))
                if t<=920 and stop==920 and scene=="edge":
                    stats["withdraw"]+=1;stats["lost"]+=r["lit"]
                if t==920 and scene=="edge":
                    stats["last"]+=1;stats["visible"]+=int(f==920)
                    if mode=="live":
                        need((f==920)==(expected in (0,3)),(k,"visible"))
                        need(r["lit"]==(stop<0 and not changed),(k,"last decision"))
            need(r["lit"]==int(blink),(mode,k,"release",r["lit"],blink))
        stats["trials"]+=1
        r.update(id=i,first=f,a=a,b=b,allow=allow,rx=rx,prior=prior,pins=trace)
        rows[k]=r;trace=[];r=None
    need(finished and len(rows)==len(items),"complete")
    return dict(stats),rows
def compare(groups):
    for w in (1,2):
        def z(m,case):return groups[m][1][f"{w}/{case}"]
        def seen(row,upto):
            # Ignore hidden sender state and drive. Retain all receiver values.
            return [q[:3]+q[5:] for q in row["pins"] if q[0]<=upto]
        for mode in MODES:
            clean=z(mode,"clean")
            need(clean["lit"] and clean["first"]<0,(mode,"positive"))
            for name in ("stop","owner","flash","write","reset","power","open","after"):
                need(not z(mode,name)["lit"],(mode,name))
            for name in ("wrong","both"):need(z(mode,name)["lit"],(mode,name,"counterexample"))
            need(z(mode,"wrong")["first"]<0 and z(mode,"write")["writes"]==1,"boundaries")
            helper=z(mode,"helper")
            need(helper["pins"]!=clean["pins"] and
                 [p[:15]+p[16:] for p in helper["pins"]]==[p[:15]+p[16:] for p in clean["pins"]],"helper")
        for name in ("boot","before_vote"):need(not z("live",name)["lit"] and z("live",name)["first"]>=0,name)
        need(z("live","blip")["first"]==920 and z("live","blip")["a"]<0 and
             not z("live","blip")["lit"] and z("late","blip")["lit"],"last pulse")
        for case,twin in (("edge/0/A1/920","clean"),("edge/1/B1/920","stop"),("edge/1/A1/920","edge/0/B1/920")):
            a=z("live",case);b=z("live",twin)
            need(seen(a,920)==seen(b,920) and seen(a,930)!=seen(b,930),("twins",case,twin))
        need(z("live","travel/1/A1/920")["lit"] and z("live","travel/2/B0/920")["lit"],"skew")
def main(out):
    out.mkdir();items=list(cases());groups={}
    with tempfile.TemporaryDirectory(prefix="rails-") as tmp:
        d=Path(tmp);fs=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items))
        for i,name in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","rails_trial",f"-Prails_trial.KIND={i}","-o","sim",*fs)
            s=execute(d,"vvp","sim",timeout=98)
            (out/(name+".txt")).write_text(s)
            groups[name]=parse(s,items,name)
            print(name,groups[name][0],flush=True)
        compare(groups)
        save(out/"summary.json",dict(inputs=pins(d,fs+["events.txt"]),stats={m:g[0] for m,g in groups.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
