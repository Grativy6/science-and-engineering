"""A clock-by-clock drive model with separate subcycle panel and contact events."""
from click_root import *
from ink_cases import DEFAULT,route,lead,hold,block
from seven_run import FIELDS
from collections import Counter
import json
FIELDS=FIELDS+[("reader_step",1),("ref_ok",1),("forced_read",1),("sense_value",6)]
def fixture():
    s=text(HERE/"ink_trial.sv")
    s=s[s.index("module ink_trial"):s.index("    ink_top #")]
    s=change(s,"module ink_trial #(parameter integer W=5,FAULT=0);","module click_trial #(parameter integer W=7,KIND=0,STAGES=2);")
    s=change(s,"reg [4:0] corrupt;","reg [6:0] corrupt;")
    s=change(s,"    wire [W-1:0] program_bit;\n","")
    s=change(s,"    wire [5:0] seen=wrong?(show==1?8:1):show;\n","")
    return s+change(text(HERE/"click_trial.svh"),"DRIVE","{"+",".join("next_button" if k=="button" else k for k,_ in FIELDS)+"}")
def events(w,code,offset,case):
    # Nominal local edges at multiples of 20. The card is acknowledged at
    # 500. A high is eligible to be sampled at 520. Interventions occur in
    # the open interval, never on a local edge.
    seq=lead(w)+hold(w,block(4)+[("end",{})]*12)
    out={i*20:(1,dict(reader_step=1,ref_ok=1,**r)) for i,(_,r) in enumerate(seq)}
    ref=route(w);wrong=route(3-w)
    def set_at(t,button,card=None,**changes):
        d=out[(t//20)*20][1].copy()
        d.update(reader_step=0,button=button,forced_read=int(card is not None),sense_value=card or 0)
        d.update(changes)
        need(t not in out,"slot")
        out[t]=(0,d)
    t=500+offset
    # Align the sensor in a separate slot before the button changes.
    read=ref if case=="lying" else code
    quality=int(case!="uncertain")
    set_at(t-1,0,read,sample_ok=quality)
    if case=="absent":
        out[520][1]["button"]=0
    else:
        set_at(t,1,read,sample_ok=quality)
        if case in ("tap","reset_tap"):
            set_at(t+1,0,read);out[520][1]["button"]=0
        elif case=="twice":
            set_at(t+1,0,ref);set_at(t+3,1,ref)
        elif case=="after":
            set_at(t+1,1,wrong)
        elif case=="preclock_reset":set_at(t+1,1,read,main_ok=0)
        else:set_at(t+1,1,ref)
        if case=="reset_tap":set_at(574,0,main_ok=0)
        if case=="reset_write":set_at(670,0,main_ok=0)
        if case=="late_stop":out[880][1]["owner_live"]=0
        if case=="stop":set_at(551,0,owner_live=0)
        if case=="repress":set_at(719,1,ref)
        if case=="repress_before":set_at(559,1,ref)
        if case=="replace":set_at(531,1,replace=1)
        if case=="pause":out[520][1]["reader_step"]=0
        if case=="swap":
            for ts,(_,r) in out.items():
                if ts>=t:r["helper"]=1-r.get("helper",0)
        if case=="early":
            set_at(467,1,0);set_at(470,0,0)
    return [(t,*out[t]) for t in sorted(out)]
def cases():
    for w in (1,2):
        ok=route(w);other=route(3-w)
        for delta in (2,5,10,14,18):
            for mode in ("hold","tap"):
                for q in range(64):
                    yield (mode,w,q,delta),events(w,q,delta,mode),int(delta==10)
        for mode in ("absent","twice","after","uncertain","lying","preclock_reset","reset_tap","reset_write",
                     "late_stop","stop","repress","repress_before","replace","swap","pause","early"):
            q=other if mode in ("twice","lying","reset_tap") else ok
            yield (mode,w,q,10),events(w,q,10,mode),1
def vectors(data):
    lines=[]
    for i,(_,steps,keep) in enumerate(data):
        lines.append(f"{i} {len(steps)} {keep}")
        for t,edge,d in steps:
            bits=0
            for k,n in FIELDS:
                z=d.get(k,DEFAULT.get(k,0))
                need(0<=z<1<<n,k)
                bits=(bits<<n)+z
            lines.append(f"{t} {edge} {bits:x}")
    return "\n".join(lines)+"\n"
def score(log,name,items):
    rows=[];all_data={};stats=Counter();done=False
    for line in log.splitlines():
        w=line.split()
        if not w:continue
        if w[0]=="obs":
            i,j,*values=map(int,w[1:])
            need(i==len(all_data) and len(rows)==j and len(values)==18,"frame")
            rows.append(values)
        elif w[0]=="PASS":need(int(w[1])==len(items),"end");done=True
        elif w[0]=="end":
            i,at,stamp,recorded,card,good,match,again,votes,vote,writes,first,bank,lit,launch=map(int,w[1:])
            (mode,person,actual,offset),events_,keep=items[i]
            need(i==len(all_data) and len(rows)==len(events_)*keep and lit<=1 and votes<=1,"order")
            z=dict(id=i,seen_at=at,stamp=stamp,valid=recorded,card=card,quality=good,match=match,
                   repeat=again,votes=votes,vote=vote,writes=writes,first=first,bank=bank,lamp=lit,launch=launch)
            key=f"{person}/{mode}/{actual}/{offset}"
            target=route(person);word=15 if person==1 else 113
            if mode in ("hold","tap"):
                held=mode=="hold";correct=actual==target
                if name in ("first","slower","previous","overwrite"):
                    need(recorded and card==actual and match==correct and good and not again,(name,key,z))
                elif name=="echo":need(stamp==target and match,(name,key,z))
                elif name=="poll":need(stamp==(target if held else -1),(name,key,z))
                expect=held and (correct or name in ("poll","echo","previous"))
                need(votes==held and lit==expect and writes==4*int(expect) and bank==word*int(expect),(name,key,z))
                if name in ("first","slower"):
                    need(at==(540 if name=="first" else 560),(name,key,z))
                    if expect:
                        need(first==(560 if name=="first" else 580) and launch-first==320,(key,z))
                if held:stats["held_lamps"]+=lit
                else:stats["tap_cards"]+=recorded
            if name=="first":
                if mode in ("twice","repress_before","early"):need(again and not writes and not lit,(key,z))
                if mode=="twice":need(card==actual and not match,key)
                if mode=="uncertain":need(recorded and card==target and not good and not match and not writes,(key,z))
                if mode=="absent":need(not recorded and not writes,key)
                if mode in ("preclock_reset","reset_tap","reset_write"):need(not recorded and not lit,key)
                if mode in ("early","pause","replace","stop","repress","late_stop"):need(not lit,(key,z))
                if mode=="late_stop":need(bank==word,key)
                if mode in ("swap","lying","after"):need(lit and card==target and match,(key,z))
            if keep:
                for j,(row,(instant,edge,d)) in enumerate(zip(rows,events_)):
                    need(row[:2]==[instant,edge] and row[4]==d.get("button",0),"schedule")
                    if name in ("first","slower") and row[12]:
                        need(row[6] and row[7]==target and row[8] and row[9] and not row[10],"evidence")
            stats["runs"]+=1;stats["starts"]+=lit;stats["observations"]+=len(rows)
            all_data[key]=dict(z,pins=rows);rows=[]
    need(done and len(all_data)==len(items),"truncated")
    return dict(stats),all_data
def compare(trials):
    for w in (1,2):
        own,other=route(w),route(3-w)
        def get(n,m="hold",value=None):return trials[n][f"{w}/{m}/{own if value is None else value}/10"]
        clean=get("first");bad=get("first","hold",other)
        need(not bad["lamp"] and clean["lamp"] and clean["launch"]==get("previous")["launch"]==880,"time")
        for n in ("previous","poll","echo"):need(get(n,"hold",other)["lamp"],n)
        need(get("overwrite","twice",other)["lamp"] and not get("first","twice",other)["lamp"],"overwrite")
        def inputs(r):return [p[:6] for p in r["pins"] if p[1] and p[0]<=520]
        need(inputs(bad)==inputs(clean),"matched observations")
        need(get("first","tap")["stamp"]==own and not get("first","tap")["votes"],"tap")
        need(get("first","lying",other)["pins"]==clean["pins"],"hidden physical change")
        draft=get("first","swap")
        need([x[:16]+x[17:] for x in draft["pins"]]==[x[:16]+x[17:] for x in clean["pins"]]
          and [x[16] for x in draft["pins"]]!=[x[16] for x in clean["pins"]],"helper")
def main(out):
    out.mkdir();items=list(cases());stim=vectors(items)
    stats={};trials={}
    with tempfile.TemporaryDirectory(prefix="click-sim-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(stim)
        for name,(kind,depth) in MODES.items():
            execute(d,"iverilog","-g2012","-s","click_trial",f"-Pclick_trial.KIND={kind}",f"-Pclick_trial.STAGES={depth}","-o","sim",*files)
            log=execute(d,"vvp","sim",timeout=90)
            (out/(name+".txt")).write_text(log)
            stats[name],trials[name]=score(log,name,items)
            print(name,stats[name],flush=True)
        compare(trials)
        save(out/"records.json",dict(inputs=pins(d,files+["events.txt"]),stats=stats))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
