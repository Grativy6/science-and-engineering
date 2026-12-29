"""Stop at the driver. Record all transitions, including lights that end before a sample."""
from atlamp_root import *
import catchup_run as prior_run
from collections import Counter
from itertools import product
from functools import lru_cache
VIEW=prior_run.VIEW
DELAY=(0,3,5,40)
OFFSETS=tuple(t for t in range(-48,49) if t)
WIDTHS=(-1,4,24)
# (previous bench case, local fall relative to tick 47, hold width, halt)
# -1 width stays down. Zero width supplies no new contact evidence.
SCENES={
    "clean":("clean",0,0,0),"local":("late_fault",-4,-1,0),
    "remote":("late_fault",0,0,0),"forward":("late_fault",36,-1,0),
    "before":("clean",-1,-1,0),"after":("clean",1,-1,0),
    "brief":("clean",-20,4,0),"bridge":("clean",-1,4,0),
    "return":("clean",32,32,0),"pause":("clean",32,32,1),
    "held":("clean",0,0,1),"late_drop":("clean",319,4,0),
    "local_only":("clean",-4,-1,0),"early":("clean",-600,24,0),
    "broken":("before",-4,-1,0),"hidden":("before",0,0,0),
    "double":("both",-4,-1,0),"owner":("owner",0,0,0),
    "reset":("reset",0,0,0),"miss":("frozen",0,0,0),
    "swap":("swap",0,0,0),"raw":("flash",0,0,0),
    "partial":("write",0,0,0),"prior":("early_no",0,0,0),
}
def fixture():
    s=prior_run.fixture().replace("catchup_trial","atlamp_trial")
    s=change(s,"rails_tx #(.STYLE(KIND==3 ? 2:0)) witness","rails_tx #(.STYLE(0)) witness")
    s=change(s,"    catchup_reader #(.STYLE(KIND)) dut",text(HERE/"atlamp_probe.svh")+"    atlamp_reader #(.CUT(KIND)) dut")
    s=change(s,'$fscanf(f,"%d %d %d",t,n,trace)==3','$fscanf(f,"%d %d %d %d %d %d",t,n,trace,offset,span,halt)==6')
    s=change(s,"                active=0;tx_beat=0;", """                watch=0;active=0;local_ok=1;asked=-1;had_pin=-1;had_gate=-1;
                tx_beat=0;""")
    s=change(s,"                    beat=instant%5==0;","""                    if(instant==900)begin zero=$time+640;watch=1;->launch_contact;end
                    if(instant==940)begin
                        if($time!=zero)$fatal(1,"edge origin");
                        asked=lamp_request;had_pin=local_ok;had_gate=gate_ok;
                    end
                    if(halt && instant>940)clock_edge=0;
                    beat=instant%5==0 && !(halt && instant>940);""")
    return change(s,'                if(lit!=rises)$fatal(1,"hidden transition");',
       '''                if(asked<0 || !watch)$fatal(1,"missing observation");
                $display("outlet %0d %0d %0d %0d %0d",t,asked,had_pin,had_gate,lamp);
                watch=0;''')
@lru_cache(None)
def base(w,name,j,speed,stop):
    m,seq=prior_run.trial(w,name,j,940,stop,speed)
    need(any(t==900 for t,_,_ in seq) and seq[-1][0]==1180,"clock")
    return tuple(seq)
def trial(w,name,at=0,length=0,j="ok",speed=3,stop=-1,d=0):
    tag=f"{w}/{name}";halt=0
    if name=="grid":
        tag+=f"/{speed}/{j}/{stop}/{d}";up="grid"
        at=(stop-940)*16-4+d;length=-1
    elif name=="pin":
        tag+=f"/{at}/{length}";up="clean"
    else:up,at,length,halt=SCENES[name]
    need(-640<at<3840 and at!=0 or length==0,tag)
    return dict(w=w,key=tag,name=name,at=at,length=length,jam=j,speed=speed,stop=stop,d=d,halt=halt),base(w,up,j,speed,stop)
def cases():
    for w in (1,2):
        for name in SCENES:yield trial(w,name)
        for f,j,t,d in product(range(4),prior_run.SINGLE,range(934,941),DELAY):
            yield trial(w,"grid",j=j,speed=f,stop=t,d=d)
        for at,width in product(OFFSETS,WIDTHS):
            if width>0 and at+width==0:continue  # recovery tied with active edge
            yield trial(w,"pin",at,width)
def vectors(items):
    cache={};buf=[]
    for i,(m,seq) in enumerate(items):
        if id(seq) not in cache:cache[id(seq)]=prior_run.vectors([(m,seq)]).split("\n",1)[1]
        buf.append(f'{i} {len(seq)} 1 {m["at"]} {m["length"]} {m["halt"]}\n')
        buf.append(cache[id(seq)])
    return "".join(buf)
def read(s,items):
    rows={};v=[];contact=[];light=[];r=None;done=False
    for line in s.splitlines():
        tag,*args=line.split()
        if tag=="PASS":need(int(args[0])==len(items),"coverage");done=True
        if tag not in ("view","end","line","light","contact","outlet"):continue
        i,*a=map(int,args);need(i==len(rows),(tag,i))
        if tag=="view":v.append(a[1:])
        elif tag=="light":light.append(a)
        elif tag=="contact":contact.append(a)
        elif tag=="end":r=dict(zip(prior_run.prev.old.COLUMNS,a,strict=True))
        elif tag=="line":r["alarm"]=a[0]
        elif tag=="outlet":
            m,_=items[i];k=m["key"]
            need(len(v)==7-m["halt"] and v[5][0]==940 and len(v[5])==len(VIEW),k)
            r.update(dict(zip(("asked","pin","gate","end_level"),a,strict=True)),id=i,edges=light,contact=contact,pins=v)
            rows[k]=r;v=[];light=[];contact=[];r=None
    need(done and len(rows)==len(items),"incomplete")
    return rows
def run(out,items,smoke=False):
    out.mkdir();groups={}
    with tempfile.TemporaryDirectory(prefix="lamp-end-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items))
        for k,n in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","atlamp_trial",f"-Patlamp_trial.KIND={k}","-o","sim",*files)
            raw=execute(d,"vvp","sim",timeout=140);(out/(n+".txt")).write_text(raw)
            if smoke:
                for tag,z in read(raw,items).items():
                    print(n,tag,z["asked"],z["gate"],z["rises"],z["contact"],z["edges"])
            else:
                groups[n]=parse(raw,items,n);print(n,groups[n][0],flush=True)
        if not smoke:
            compare(groups)
            save(out/"summary.json",dict(inputs=pins(d,files+["events.txt"]),stats={n:g[0] for n,g in groups.items()}))

def reference(m,request,mode):
    # Interval arithmetic separate from the HDL. A direct output mask
    # subtracts a contact interruption from the registered high interval.
    at,span=m["at"],m["length"]
    end=3840 if m["halt"] else 320
    on=1 if m["w"]==1 else 8
    intervals=[(0,end)] if request else []
    restore=at+span if span>0 else end
    if request and span and mode!="old":
        if mode=="mask":
            intervals=[(0,min(end,at)),(max(0,restore),end)]
        elif at<0:
            if mode=="held" or restore>0:intervals=[]
        else:intervals=[(0,min(at,end))]
    expected=[]
    for first,last in intervals:
        if first>=last:continue
        expected.append([first,on])
        if last<3840:expected.append([last,0])
    return expected
def parse(s,items,mode):
    rows=read(s,items);counts=Counter()
    for m,_ in items:
        k=m["key"];z=rows[k];at=m["at"];span=m["length"]
        expected=[] if span==0 else [[at,0]]+([[at+span,1]] if span>0 else [])
        need(z["contact"]==expected,(k,"contact",z["contact"],expected))
        need(z["pin"]==int(not(span and at<0 and (span<0 or at+span>0))),(k,"pin"))
        if m["name"]=="grid":
            request=int(prior_run.expected_pin(dict(m,at=940),940)==2)
        else:request=int(m["name"] not in ("owner","reset","miss","raw","partial","prior"))
        need(z["asked"]==request,(k,"request",z["asked"],request))
        need(z["edges"]==reference(m,request,mode),(mode,k,"actual",z["edges"],reference(m,request,mode)))
        rises=[t for t,value in z["edges"] if value]
        need(len(rises)==z["rises"] and z["votes"]<=1,(k,"count"))
        need(z["end_level"]==(z["edges"][-1][1] if z["edges"] else 0),(k,"end"))
        if mode!="mask":need(len(rises)<=1 and all(t==0 for t in rises),"registered")
        if request:
            need(z["vote"]==560 and z["writes"]==4 and z["bank"]==(15 if m["w"]==1 else 113),(k,"bank"))
        counts["runs"]+=1
        if m["name"]=="grid":
            n="delay_"+str(m["d"])
            counts[n]+=1;counts[n+"_requests"]+=request;counts[n+"_starts"]+=len(rises)
        elif m["name"]=="pin":
            n="before" if at<0 else "after"
            counts[n]+=1;counts[n+"_lit"]+=int(bool(rises));counts[n+"_two"]+=int(len(rises)==2)
            counts[n+"_missed"]+=int(bool(rises) and not z["lit"])
    return dict(counts),rows
def compare(groups):
    # Compare every upstream record. Ignore only the measured output.
    for m,_ in cases():
        k=m["key"];old=groups["old"][1][k]
        for name in MODES:
            z=groups[name][1][k]
            need(all(z[u]==old[u] for u in ("request","vote","votes","writes","bank","asked","alarm")),(name,k,"authority"))
            need(all(a[:14]+a[15:]==b[:14]+b[15:] for a,b in zip(z["pins"],old["pins"],strict=True)),(name,k,"upstream"))
    for w in (1,2):
        def r(n,mode="held"):return groups[mode][1][f"{w}/{n}"]
        need(r("clean")["edges"]==r("swap")["edges"] and r("clean")["pins"]!=r("swap")["pins"],"helper")
        need(not r("local")["rises"] and r("remote")["rises"] and r("forward")["edges"][-1][0]==36,"travel")
        need(not r("brief")["rises"] and r("brief","level")["rises"]==1,"memory")
        need(r("return")["rises"]==1 and r("return","mask")["rises"]==2,"relight")
        need(r("held")["end_level"] and not r("pause")["end_level"],"stopped clock")
        need(not r("before")["rises"] and r("after")["rises"]==1 and not r("after")["lit"],"one unit")
        need(r("partial")["writes"]==1 and r("raw")["writes"]==0,"earlier checks")
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),list(cases()))
