"""Reuse the two electrical paths and put the reader on a one-frame hold."""
from catchup_root import *
import rails_run as prev
from itertools import product
from collections import Counter
from functools import lru_cache
JAMS=prev.JAMS
SINGLE=prev.SINGLE
TIMES=range(914,942)
STORIES=("clean","slow_b","slow_a","late_fault","probe_only","early_no","tap","open",
         "frozen","miss_probe","no_step","pause","short_owner","owner","swap","reset",
         "power","flash","write","before","both","after","ref","wire_blip","source_late")
VIEW=prev.old.PINS+"advance qualified waiting kept fresh event".split()
def fixture():
    s=prev.fixture().replace("rails_trial","catchup_trial").replace("rails_reader","catchup_reader")
    s=change(s,"rails_tx #(.STYLE(KIND)) witness","rails_tx #(.STYLE(KIND==3 ? 2:0)) witness")
    s=change(s,"    reg previously_allowed,prior_send,prior_frame,beat;","""    reg previously_allowed,prior_send,prior_frame,beat;
    wire advance,qualified,waiting,kept,fresh;
    reg [4:0] path;
    reg [2:0] before_event;""")
    s=change(s,"                    prior_send=send;alarm_before=alarm;","""                    prior_send=send;alarm_before=alarm;
                    path={advance,qualified,waiting,kept,fresh};
                    before_event=event_out;""")
    s=change(s,"if(trace && beat && instant>=900 && instant<=940)","if(trace && beat && instant>=915 && instant<=945)")
    s=change(s,'",t,idx,instant,beat,',' %0d %0d %0d %0d %0d %0d",t,idx,instant,beat,')
    return change(s,"raw,lamp,draft,before_show);","raw,lamp,draft,before_show,path[4],path[3],path[2],path[1],path[0],before_event);")
@lru_cache(None)
def fixed(w,speed,base):
    # Share the settled prefix. Retain every change, probe, reader beat
    # and injection slot. Delay is driven by timestamps, not row count.
    _,seq=prev.trial(w,base,speed=speed)
    out=[];last=None
    for t,e,row in seq:
        if e or t%5==0 or 899<=t<=941 or row!=last:out.append((t,e,row))
        last=row
    return tuple(out)
def trial(w,scene,j="ok",at=920,stop=-1,speed=3):
    key=f"{w}/{scene}"
    if scene=="grid":key+=f"/{speed}/{j}/{at}/{stop}"
    if scene=="slow_b":j="A1";stop=920;speed=1
    if scene=="slow_a":j="B0";stop=920;speed=2
    if scene=="late_fault":j="A1";at=940;stop=940;speed=1
    if scene=="probe_only":j="A1"
    if scene=="early_no":stop=920;speed=0
    if scene=="tap":stop=927
    if scene=="both":stop=920;j="both";at=940
    if scene=="before":stop=920;speed=3
    if scene=="wire_blip":j="B1"
    if scene=="source_late":stop=940
    if scene=="after":stop=941
    base={"flash":"flash","write":"write","swap":"helper"}.get(scene,"clean")
    m,v=JAMS[j];seq=[]
    for t,e,row in fixed(w,speed,base):
        if 900<=t:
            row=row.copy()
            if t==stop:row["drive_tap"]=prev.old.route(3-w)
            if t>=at and (scene!="wire_blip" or t==at):row.update(force_mask=m,force_value=v)
            if scene=="frozen" and t>=920 or scene=="miss_probe" and t==930:row["freeze"]=1
            if scene=="no_step" and t==920 or scene=="pause" and t==940:row["reader_step"]=0
            if scene=="short_owner" and t==927 or scene=="owner" and t==940:row["owner_live"]=0
            if scene=="reset" and t==927:row["main_ok"]=0
            if scene=="ref" and t==927:row["ref_ok"]=0
            if scene=="power" and t==927:row["panel_supply"]=0
            if scene=="open" and t>=927:row["wire_open"]=1
            if scene=="before" and t>=920:row["prewire"]=1
        seq.append((t,e,row))
    return dict(w=w,key=key,scene=scene,jam=j,at=at,stop=stop,speed=speed),seq
def cases():
    for w in (1,2):
        for name in STORIES:yield trial(w,name)
        for f,j,t in product(range(4),("ok",*SINGLE),TIMES):
            for at in ((920,940) if j!="ok" else (920,)):
                yield trial(w,"grid",j,at,t,f)
def vectors(items):
    # The common initial conditions dominate these schedules. Pack each
    # immutable input row once while the item list keeps it alive.
    cache={};lines=[]
    for i,(_,seq) in enumerate(items):
        lines.append(f"{i} {len(seq)} 1")
        for t,e,d in seq:
            p=id(d)
            if p not in cache:
                word=0
                for k,n in prev.FIELDS:
                    x=d.get(k,prev.old.DEFAULT.get(k,0))
                    need(0<=x<1<<n,(k,x));word=word<<n|x
                cache[p]=format(word,"x")
            lines.append(f"{t} {e} {cache[p]}")
    return "\n".join(lines)+"\n"
def read(s,items):
    rows={};trace=[];r=None;done=False
    for ln in s.splitlines():
        tag,*args=ln.split()
        if tag=="PASS":need(int(args[0])==len(items),"coverage");done=True
        if tag=="view":
            i,idx,*v=map(int,args);need(len(v)==len(VIEW) and i==len(rows),"view")
            trace.append(v)
        if tag=="end":
            i,*v=map(int,args)
            need(i==len(rows) and r is None,"order")
            r=dict(zip(prev.old.COLUMNS,v,strict=True))
        if tag!="line":continue
        i,f,a,b,allow,rx,prior=map(int,args)
        meta,_=items[i];k=meta["key"]
        need(i==len(rows) and [q[0] for q in trace]==list(range(915,946,5)),k)
        need(trace[1][5]==rx and trace[1][8]==allow and trace[1][9]==prior,k)
        r.update(id=i,first=f,a=a,b=b,pins=trace)
        rows[k]=r;trace=[];r=None
    need(done and len(rows)==len(items),"incomplete")
    return rows
def run(out,items,selected,smoke=False):
    out.mkdir();groups={}
    with tempfile.TemporaryDirectory(prefix="wait-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items))
        for name in selected:
            k=MODES.index(name)
            execute(d,"iverilog","-g2012","-s","catchup_trial",f"-Pcatchup_trial.KIND={k}","-o","sim",*files)
            s=execute(d,"vvp","sim",timeout=150)
            (out/(name+".txt")).write_text(s)
            if smoke:
                for key,z in read(s,items).items():
                    print(name,key,z["vote"],z["start"],z["writes"],z["first"],*(str(q[5])+"/"+''.join(map(str,q[17:])) for q in z["pins"][1:6:4]))
            else:
                groups[name]=parse(s,items,name)
                print(name,groups[name][0],flush=True)
        if not smoke:
            compare(groups)
            save(out/"summary.json",dict(inputs=pins(d,files+["events.txt"]),stats={m:g[0] for m,g in groups.items()}))

def expected_pin(m,edge):
    # A persistent stop flips 10 to 01. The delayed fixture path needs
    # three slots on this grid. A clamp at the pin takes effect immediately.
    delta=edge-m["stop"]
    mask=0 if delta<0 else 3 if delta>=3 else (3^m["speed"])
    return prev.clamp(2^mask,m["jam"]) if edge>=m["at"] else 2^mask
def parse(s,items,mode):
    rows=read(s,items);stats=Counter()
    for m,_ in items:
        key=m["key"];z=rows[key];w=m["w"];name=m["scene"]
        # Original reader pauses if its requested decision step is missing.
        target=920 if mode=="now" and name!="no_step" else 940
        first,end=z["pins"][1],z["pins"][5]
        need(z["lit"]==z["rises"]<=1 and z["votes"]<=1,(key,"single use"))
        # One registered pulse may span four link samples. Only its start
        # should coincide with the final action event. An owner can end it early.
        need(all(v[14]==0 or (z["lit"] and target<=v[0]<target+20 and
                 (v[0]!=target or v[22]==2)) for v in z["pins"]),(key,"effect window"))
        if name=="clean":need(all(bool(v[14])==(target<=v[0]<target+20) for v in z["pins"]),"pulse length")
        if z["lit"]:
            need(z["start"]==target and z["vote"]==560 and z["writes"]==4 and
                 z["bank"]==(15 if w==1 else 113),(mode,key,"receipt"))
            if mode=="wait":
                need(first[8] and not first[17] and not first[22] and end[8] and end[17:]==[1,1,1,1,1,2],(key,"recheck"))
        stats["trials"]+=1
        if name!="grid":continue
        p=expected_pin(m,920);q=expected_pin(m,940)
        need(first[5]==p and end[5]==q and z["writes"]==4 and z["vote"]==560,(key,mode,"pins",first[5],p,end[5],q))
        probes=(m["jam"]=="ok" or m["at"]==940)
        must_light=(p==2 and (mode in ("now","cached") or (q==2 and (probes or mode=="plain"))))
        need(z["lit"]==must_light,(key,mode,"expected",p,q,probes,z["lit"]))
        if mode=="wait":need(first[17]==0 and first[22]==0 and end[21] and end[19],(key,"time"))
        at=m["at"];t=m["stop"]
        def collect(bucket):
            stats[bucket]+=1;stats[bucket+"_starts"]+=z["lit"]
        if m["jam"]=="ok":
            if t<=920:collect("honest")
            continue
        if at==920 and t<=920:collect("original")
        if at==920 and 920<t<=940:collect("in_wait")
        if at==940 and 934<=t<=940:collect("moved")
        if t<=937:collect("margin")
        if at==940 and 938<=t<=940:collect("late")
        if t==941:collect("after")
    return dict(stats),rows
def compare(groups):
    for w in (1,2):
        def row(case,mode="wait"):return groups[mode][1][f"{w}/{case}"]
        for mode in MODES:
            def x(k):return row(k,mode)
            need(x("clean")["lit"] and x("swap")["lit"] and x("after")["lit"],(w,mode,"positive"))
            need(not x("flash")["votes"] and x("write")["writes"]==1 and not x("write")["lit"],"retention")
            need(not x("early_no")["lit"] and not x("wire_blip")["lit"],"no rescue")
            need(x("swap")["pins"]!=x("clean")["pins"] and
                 all(a[:15]+a[16:]==b[:15]+b[16:] for a,b in zip(x("swap")["pins"],x("clean")["pins"],strict=True)),"draft")
        for case in ("slow_a","slow_b"):
            need([row(case,n)["lit"] for n in MODES]==[0,1,1,0,0],case)
        for case in ("probe_only","tap","frozen","miss_probe","no_step","pause","short_owner","owner","reset","power","ref","open"):
            need(not row(case)["lit"],(case,w))
        for case in ("before","both","late_fault","source_late"):
            need(row(case)["lit"],(case,"limit"))
        need(row("frozen","unchecked")["lit"] and row("frozen")["pins"][5][5]==2,"stale pin")
        need(row("tap","cached")["lit"] and not row("tap","plain")["lit"],"new sample")
        need(row("late_fault")["pins"][5][5]==2 and row("late_fault")["first"]==945,"last tick")
        # At the new boundary the old go is identical to a real go. Ignore
        # only the hidden panel state and sender levels. Compare through 47.
        for a,b in zip(row("clean")["pins"],row("late_fault")["pins"],strict=True):
            if a[0]<=940:need(a[:3]+a[5:]==b[:3]+b[5:],"equal reads")
        for f,j,t in product(range(4),("ok",*SINGLE),range(914,922)):
            z=row(f"grid/{f}/{j}/920/{t}","now")
            need(z["lit"]==(expected_pin(dict(stop=t,jam=j,speed=f,at=920),920)==2),"baseline")
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),list(cases()),MODES)
