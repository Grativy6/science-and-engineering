"""Full simulation. Jam times are measured at the receiving pin, before that slot's samples."""
from pilot_root import *
from gap_run import drive,FIELDS as PRIOR,DEFAULT,COLUMNS,route
from collections import Counter
from itertools import product
import settle_run
FIELDS=PRIOR+[("jam",2),("lagged",1),("prewire",1),("tx_skip",1),("rx_skip",1)]
STORIES=("clean","withdraw","late_high","early_high","stuck_at_boot","mid_write","reset","normal_flash",
  "before_encoder","open","bad_delay","brief","pause_tx","pause_rx","helper","late_owner","held",
  "loss","last_high","last_low","after_release","clamp_low","too_close","tap","blink_high")
PINS="time beat clock source tx rx slot frame pass_seen alarm_before alarm_after vote strobe bank lamp draft show".split()
END="first_fault missed_low missed_high permit_at_release wire_at_release alarm_at_release".split()
def fixture():
    s=settle_run.fixture().replace("module settle_trial","module pilot_trial")
    pack=lambda fs:"{"+",".join("next_button" if k=="button" else k for k,_ in fs)+"}"
    s=change(s,pack(settle_run.light_run.FIELDS)+"=vector;",pack(FIELDS)+"=vector;")
    s=change(s,"    settled_reader #(.KIND(KIND)) dut(.pending(pending_check),.*);",text(HERE/"pilot_fixture.svh"))
    s=change(s,"active=0;raw=0;pending=0;button=0;","active=0;tx_beat=0;rx_beat=0;raw=0;pending=0;button=0;raised=-1;first_hi=-1;first_lo=-1;alarm_at_release=0;wire_at_release=-1;stamp_at_release=-1;")
    s=change(s,"                    if(clock_edge)begin","""                    beat=instant%5==0;
                    seen_wire=wire_in;transmitted=encoded;slot_before=scan_phase;
                    prior_frame=frame_ok;previously_allowed=returned;
                    prior_send=send;alarm_before=alarm;
                    if(instant==920)begin
                        alarm_at_release=alarm;wire_at_release=wire_in;stamp_at_release=returned;
                    end
                    tx_beat=beat && !tx_skip;rx_beat=beat && !rx_skip;
                    if(clock_edge)begin""")
    x=s.index('                    if(trace)$display')
    y=s.index('                $display("end ',x)
    cols="t idx instant beat clock_edge prior_send transmitted seen_wire slot_before prior_frame previously_allowed alarm_before alarm before_vote strobe raw lamp draft before_show".split()
    s=s[:x]+"""                    if(|alarm && raised<0)raised=instant;
                    if(alarm[0] && first_hi<0)first_hi=instant;
                    if(alarm[1] && first_lo<0)first_lo=instant;
"""+'                    if(trace && instant>=470)$display("view'+' %0d'*len(cols)+'",'+','.join(cols)+');\n'+"""                    clk=0;tx_beat=0;rx_beat=0;#2;prior_time=instant;
                end
"""+s[y:]
    return s[:s.index('                $display("guard ')]+('                $display("line %0d %0d %0d %0d %0d %0d %0d",t,raised,first_hi,first_lo,stamp_at_release,wire_at_release,alarm_at_release);\n')+s[s.index('                if(lit!=rises)'):]
def trial(w,name,at=-1,jam=0):
    prior={"helper":"swap","normal_flash":"light","early_high":"light","late_owner":"owner","held":"held",
           "reset":"reset","tap":"tap","loss":"panel_power","mid_write":"writing"}.get(name,"clean")
    if name in ("late_high","before_encoder","withdraw","last_high","last_low","final","too_close","blink_high"):
        trip=919 if name=="too_close" else 911
    else:trip=None
    if name in ("early_high","stuck_at_boot","late_high","last_high","after_release"):
        jam=1;at={"early_high":515,"stuck_at_boot":0,"late_high":911,"last_high":920,"after_release":921}[name]
    if name in ("clamp_low","last_low"):jam=2;at=491 if name=="clamp_low" else 920
    ref,steps0,_=drive(w,prior)
    pulses={t:r for t,e,r in steps0}
    # Include every new value, every controller step, and every pilot sample.
    times=sorted(set(pulses)|set(range(0,1181,5))|{911,912,913,914,916,917,918,919,921,922,923,531,532,533,534,491,492,511,512,513,514,at})
    keep=int(name not in ("scan","final"))
    if keep:times=sorted(set(times)|set(range(478,574))|set(range(899,942)))
    seq=[];d={}
    for t in times:
        if t<0:continue
        if t in pulses:d=pulses[t].copy()
        r=d.copy()
        r.update(reader_step=int(t%20==0),direct_link=int(name in ("late_high","withdraw")),
                 jam=jam if t>=at>=0 else 0,wire_open=int(name=="open" and t>=515),
                 lagged=int(name=="bad_delay"),prewire=int(name=="before_encoder" and t>=911),
                 tx_skip=int(name=="pause_tx" and t==490),rx_skip=int(name=="pause_rx" and t==490))
        if name=="brief" and 531<=t<534:r["jam"]=1
        if name=="blink_high" and 915<=t<921:r["jam"]=1
        if trip is not None and t==trip:r["drive_tap"]=route(3-w)
        seq.append((t,int(t%20==0),r))
    return dict(w=w,name=name,at=at,jam=jam),seq,keep
def cases():
    for w in (1,2):
        for tag in STORIES:yield trial(w,tag)
        for t in range(480,922):yield trial(w,"scan",t,1)
        for t,j in product(range(900,925),[1,2,3]):yield trial(w,"final",t,j)
def key(a):
    parts=[a["w"],a["name"]]
    if a["name"] in ("scan","final"):parts.extend([a["at"],a["jam"]])
    return "/".join(map(str,parts))
def vectors(items):
    need(sum(n for _,n in FIELDS)<=192,"width")
    result=[]
    for i,(_,seq,keep) in enumerate(items):
        result.append(f"{i} {len(seq)} {keep}")
        for t,edge,d in seq:
            z=0
            for k,n in FIELDS:
                x=d.get(k,DEFAULT.get(k,0));need(0<=x<1<<n,(k,x));z=z<<n|x
            result.append(f"{t} {edge} {z:x}")
    return "\n".join(result)+"\n"
def low_after(t):return 5+20*((t-5+19)//20)
def high_after(t):return 10+20*((t-10+19)//20)
def parse(s,items,mode):
    counts=Counter();data={};trace=[];r=None;done=False
    for ln in s.splitlines():
        row=ln.split()
        if not row:continue
        if row[0]=="PASS":need(int(row[1])==len(items),"coverage");done=True
        if row[0]=="view":
            i,j,*v=map(int,row[1:]);need(len(v)==len(PINS) and i==len(data),"view")
            trace.append(v)
        if row[0]=="end":
            i,*v=map(int,row[1:]);need(i==len(data) and r is None,"ending")
            r=dict(zip(COLUMNS,v,strict=True))
        if row[0]!="line":continue
        i,*v=map(int,row[1:]);meta,seq,keep=items[i];k=key(meta)
        r.update(dict(zip(END,v,strict=True)),id=i,pins=trace)
        w=meta["w"];name=meta["name"];t=meta["at"];j=meta["jam"]
        need(r["lit"]==r["rises"]<=1 and r["votes"]<=1,(k,"repeat"))
        need(len(trace)==keep*sum(t0>=470 for t0,_,_ in seq),"detail")
        if r["lit"]:need(r["start"]==920 and r["bank"]==(15 if w==1 else 113) and r["writes"]==4 and r["vote"]==560,(mode,k,"grant"))
        if name=="scan":
            if mode!="steady":
                need(r["missed_low"]==low_after(t) and r["missed_high"]<0,(k,mode,"detection",r["first_fault"]))
            expected=True if mode=="steady" else t>905 if mode=="high" else t>920
            need(r["lit"]==int(expected),(mode,k,"onset",r["lit"]))
            if t<=920:counts["high"]+=1;counts["high_lamps"]+=r["lit"];counts["high_seen"]+=int(r["missed_low"]>=0)
        elif name=="final":
            # Panel actually lost permission at 911. The receiver must
            # sample it at the final edge. Faults at 921+ are too late.
            standard=1 if j==3 and mode!="middle" else j
            if mode!="steady":
                if standard==1:need(r["missed_low"]==low_after(t),(k,mode,"test low"))
                if standard==2:need(r["missed_high"]==high_after(t),(k,mode,"test high"))
            expected=(t<=920 and ((mode=="steady" and standard==1) or
                (mode=="high" and standard==1 and t>905) or
                (mode=="low" and standard==2 and t>910) or
                (mode=="middle" and standard==3 and t>910)))
            need(r["lit"]==int(expected),(k,mode,"final",r["lit"],r["first_fault"]))
            if t<=920 and (j!=3 or mode=="middle"):
                counts[f"late_{j}"]+=1;counts[f"late_{j}_starts"]+=r["lit"]
        counts["runs"]+=1;counts["samples"]+=len(trace)
        data[k]=r;r=None;trace=[]
    need(done and len(data)==len(items),"complete")
    return dict(counts),data
def compare(group):
    for w in (1,2):
        def z(m,k):return group[m][1][f"{w}/{k}"]
        for m in MODES:
            clean=z(m,"clean")
            need(clean["lit"] and clean["first_fault"]<0,(m,w,"positive"))
            for k in ("withdraw","normal_flash","mid_write","late_owner","held","tap","loss","reset","open"):
                need(not z(m,k)["lit"],(m,w,k))
            need(z(m,"late_owner")["writes"]==4 and z(m,"mid_write")["writes"]==1,(m,"marks"))
            path=lambda x,omit:[[v for j,v in enumerate(q) if j not in omit] for q in x["pins"]]
            helper=z(m,"helper")
            need(path(clean,[15])==path(helper,[15]) and helper["pins"]!=clean["pins"],"draft")
            # A frozen input before the encoder follows the clean waveform
            # through release. The clean panel powers down its lamp at 1041.
            upstream=z(m,"before_encoder")
            diff=[x[0] for x,y in zip(path(clean,[3]),path(upstream,[3]),strict=True) if x!=y]
            need(upstream["lit"] and upstream["first_fault"]<0 and diff and min(diff)>=1041,(m,"upstream",diff[:1]))
            if m!="steady":
                for k in ("bad_delay","pause_tx","pause_rx"):
                    need(not z(m,k)["lit"] and z(m,k)["first_fault"]>=0,(m,k,"alignment"))
                need(z(m,"brief")["lit"] and z(m,"brief")["first_fault"]<0,(m,"transient"))
        need(z("high","blink_high")["lit"] and not z("low","blink_high")["lit"] and
             z("low","blink_high")["first_fault"]<0,"brief final")
        need(z("steady","early_high")["lit"] and not z("low","early_high")["lit"],"original")
        need(z("high","late_high")["lit"] and not z("low","late_high")["lit"],"polarity")
        first=z("low","late_high");second=z("low","withdraw")
        for a,b in zip(first["pins"],second["pins"],strict=True):
            need(a[0]==b[0],"aligned")
            if a[0]<=920:need(a[:3]+a[5:]==b[:3]+b[5:],("paired input",a[0]))
        need(first["first_fault"]==925 and second["first_fault"]<0,"later diagnosis")
def main(out):
    out.mkdir();items=list(cases());stats={}
    print(len(items),"histories",flush=True)
    with tempfile.TemporaryDirectory(prefix="probe-wire-") as wd:
        d=Path(wd);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items))
        for k,name in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","pilot_trial",f"-Ppilot_trial.KIND={k}","-o","sim",*files)
            s=execute(d,"vvp","sim",timeout=105)
            (out/(name+".txt")).write_text(s)
            stats[name]=parse(s,items,name)
            print(name,stats[name][0],flush=True)
        compare(stats)
        save(out/"results.json",dict(inputs=pins(d,files+["events.txt"]),stats={m:r[0] for m,r in stats.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
