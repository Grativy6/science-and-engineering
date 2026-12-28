"""Matched drives, raw pickups and slow reports on the integrated PECAN gate."""
from gap_root import *
from ink_cases import route,DEFAULT
from light_run import FIELDS as OLD,COLUMNS
from collections import Counter
from itertools import product
import settle_run
FIELDS=OLD+[("drive_tap",6),("pickup",6)]+[(k,1) for k in ("panel_supply","reference_b","direct_link","wire_open","stale_high")]
STORIES=("clean","light","electrical","blind_optics","hidden","no_memory","brightness","dark","double","glare",
         "current_noise","optic_noise","panel_power","cut","stuck","too_late","writing","owner","swap","reset","held",
         "tap","reference","lens","after_arm","before_arm","reconnected","disabled","duplicate","clock_gap")
def fixture():
    s=settle_run.fixture().replace("module settle_trial","module gap_trial")
    s=change(s,"    settled_reader #(.KIND(KIND)) dut(.pending(pending_check),.*);",text(HERE/"gap_fixture.svh"))
    s=change(s,"active=0;raw=0;pending=0;button=0;","active=0;arms=0;enabled_at=-1;first_contact=-1;first_return=-1;raw=0;pending=0;button=0;")
    pack=lambda src:"{"+",".join("next_button" if k=="button" else k for k,_ in src)+"}"
    s=change(s,pack(OLD)+"=vector;",pack(FIELDS)+"=vector;\n                    if(idx==0)drove_at=$time;")
    s=change(s,"                    if(clock_edge)begin","""                    issued=clock_edge && commission;
                    if(issued)begin arms=arms+1;enabled_at=instant;end
                    before_send=send;before_return=returned;
                    if(clock_edge)begin""")
    cols="t idx instant clock_edge before_show prior_face drive_tap pickup before_seen prior_l prior_r button issued before_send before_return send returned before_vote strobe raw lamp draft recorded card".split()
    s=s[:s.index('                    if(trace)$display')]+('                    if(trace)$display("view'+' %0d'*len(cols)+'",'+','.join(cols)+');\n')+s[s.index('                    clk=0;#2;prior_time=instant;'):]
    return change(s,'                if(lit!=rises)', '                $display("line %0d %0d %0d %0d %0d",t,arms,enabled_at,first_contact,first_return);\n                if(lit!=rises)')
def fixture():
    s=settle_run.fixture().replace("module settle_trial","module gap_trial")
    pack=lambda fields:"{"+",".join("next_button" if k=="button" else k for k,_ in fields)+"}"
    s=change(s,pack(OLD)+"=vector;",pack(FIELDS)+"=vector;\n                    if(idx==0)drove_at=$time;")
    s=change(s,"    settled_reader #(.KIND(KIND)) dut(.pending(pending_check),.*);",text(HERE/"gap_fixture.svh"))
    s=change(s,"active=0;raw=0;pending=0;button=0;","active=0;arms=0;enabled_at=-1;first_contact=-1;first_return=-1;raw=0;pending=0;button=0;")
    s=change(s,"                    if(clock_edge)begin","""                    issued=clock_edge && commission;
                    if(issued)begin arms=arms+1;enabled_at=instant;end
                    before_send=send;before_return=returned;
                    if(clock_edge)begin""")
    cols="t idx instant clock_edge before_show prior_face drive_tap pickup before_seen prior_l prior_r button issued before_send before_return send returned before_vote strobe raw lamp draft recorded card".split()
    s=s[:s.index('                    if(trace)$display')]+('                    if(trace)$display("view'+' %0d'*len(cols)+'",'+','.join(cols)+');\n')+s[s.index("                    clk=0;#2;prior_time=instant;"):]
    s=s[:s.index('                $display("guard ')]+('                $display("line %0d %0d %0d %0d %0d",t,arms,enabled_at,first_contact,first_return);\n')+s[s.index('                if(lit!=rises)'):]
    return s
def drive(w,name="grid",kind=0,at=530,width=1,shape=0,fast=False,keep=False):
    # kind 0 driver transient, 1 optical anomaly, 2 downstream of every tap,
    # 3 driver and face only, 4 electrical false alarm, 5 optical false alarm.
    a=route(w);b=route(3-w)
    if name!="grid" and name!="late":
        kind=1
        if name in ("clean","panel_power","cut","owner","swap","reset","held","tap","reference","disabled","duplicate","clock_gap"):width=0
        if name in ("electrical","brightness","dark","double"):kind=0
        if name=="blind_optics":kind=3
        if name=="hidden":kind=2
        if name=="dark":shape=1
        if name=="double":shape=2
        if name=="no_memory":fast=True
        if name=="brightness":at=527
        if name=="glare":width=7
        if name=="current_noise":kind=4
        if name=="optic_noise":kind=5
        if name=="too_late":at=919
        if name=="writing":at=624
        if name=="lens":at=580
        if name=="before_arm":at=496
        if name=="after_arm":at=503
    mask=(b,0,9)[shape]
    press=510 if name=="held" else 530
    end=576 if name=="held" else 531 if name=="tap" else 541
    # Keep the same physical output drive and the old qualified reports
    # throughout. A six-slot persistence filter feeds the three slow paths.
    def true(t,types):
        if not 481<=t<1041:return 0
        return mask if kind in types and at<=t<at+width else a
    def current(t):return true(t,(0,3,4))
    def face(t):return true(t,(0,1,2,3))
    def raw(t):return true(t,(0,1,5))
    # A raw excursion only reaches the reporting pipeline once it has
    # lasted six slots. Inputs are constant outside a single excursion.
    def filtered(t):
        if not 486<=t<1046:return 0
        if kind in (0,1,5) and width>=6 and at+5<=t<at+width+5:return mask
        return a
    boot={t:d for t,edge,d in settle_run.click_run.events(w,a,10,"hold") if edge}
    seq=[];prev=None
    times=sorted(set(boot)|set(range(479,603))|set(range(at-1,at+width+14))|{624,625,919,920,921,1041,1046,1051})
    for t in times:
        if not 0<=t<=1180:continue
        edge=int(t in boot);d=boot[t//20*20].copy()
        d.update(button=int(press<=t<end or name=="duplicate" and 550<=t<552),
            reader_step=edge,right_id=5,ref_ok=1,extinguish=63,illuminate=face(t),broken=7,
            bad_primary=filtered(t-1),bad_l=filtered(t-3),bad_r=filtered(t-5),
            drive_tap=current(t),pickup=raw(t),panel_supply=int(not (name=="panel_power" and 512<=t<514)),
            reference_b=int((w==2)^(name=="reference" and t>=526)),direct_link=int(fast),
            wire_open=int((name=="cut" and 528<=t<552) or (name=="reconnected" and 529<=t<534)),
            stale_high=int(name=="stuck" and t>=516))
        if name=="owner" and t==920:d["owner_live"]=0
        if name=="swap" and t>=press:d["helper"]=1-d.get("helper",0)
        if name=="reset" and t==550:d["main_ok"]=0
        if name=="disabled" and t==540:d["reader_step"]=0
        if name=="clock_gap" and t==520:d["reader_step"]=0
        now=tuple(d[k] for k in ("button","illuminate","bad_primary","bad_l","bad_r","drive_tap","pickup","panel_supply","reference_b","wire_open","stale_high"))+(d.get("main_ok",1),)
        if edge or prev!=now or keep and (480<=t<=581 or at-1<=t<at+width+10):
            seq.append((t,edge,d))
        prev=now
    return dict(w=w,kind=kind,at=at,width=width,shape=shape,fast=int(fast),press=press,name=name),seq,int(keep)
def cases():
    for w in (1,2):
        for s in STORIES:yield drive(w,s,keep=True)
        for k,t,n,f in product(range(3),range(521,540),range(1,9),range(3)):
            yield drive(w,kind=k,at=t,width=n,shape=f)
        for t,fast in product(range(900,924),[0,1]):
            yield drive(w,"late",1,t,1,0,fast,True)
def vectors(items):
    need(sum(n for k,n in FIELDS)<=192,"input size")
    lines=[]
    for i,(_,seq,keep) in enumerate(items):
        lines.append(f"{i} {len(seq)} {keep}")
        for t,step,d in seq:
            x=0
            for key,n in FIELDS:
                v=d.get(key,DEFAULT.get(key,0));need(0<=v<1<<n,key)
                x=(x<<n)+v
            lines.append(f"{t} {step} {x:x}")
    return "\n".join(lines)+"\n"
def key(a):
    suffix=[a['kind'],a['at'],a['width'],a['shape']] if a['name']=="grid" else [a['at'],a['fast']] if a['name']=="late" else []
    return "/".join(map(str,[a["w"],a["name"],*suffix]))
def parse(s,items,name):
    counts=Counter();cases_={};trace=[];z=None;done=False
    for line in s.splitlines():
        q=line.split()
        if not q:continue
        if q[0]=="view":
            i,j,*row=map(int,q[1:])
            need(len(row)==22 and i==len(cases_) and j==len(trace),"timeline")
            trace.append(row)
        if q[0]=="end":
            i,*fields=map(int,q[1:]);need(z is None and i==len(cases_),"order")
            z=dict(zip(COLUMNS,fields,strict=True))
        if q[0]=="PASS":need(int(q[1])==len(items),"pass");done=True
        if q[0]!="line":continue
        i,arms,en,drop,rx=map(int,q[1:]);a,seq,keep=items[i];w=a["w"];kind=a["kind"];tag=a["name"]
        z.update(id=i,arms=arms,enable=en,drop=drop,receive=rx,rows=trace)
        need(len(trace)==keep*len(seq) and i==len(cases_) and arms<=1,("review",name,i,arms))
        need(z["lit"]==z["rises"]<=1 and z["votes"]<=1,(name,key(a),z["lit"]))
        if z["lit"]:
            need(z["votes"] and z["writes"]==4 and z["bank"]==(15 if w==1 else 113) and z["start"]==920,(name,i,"light"))
        if tag=="grid":
            need(arms==1 and en==500,"commission")
            family=("driver","optics","downstream")[kind]
            if name in ("panel","one"):
                need(z["lit"]==(kind==2) and z["votes"]==z["lit"] and z["writes"]==4*z["lit"],(i,a,name,z["lit"]))
            if name in ("previous","after"):
                need(z["lit"]==(kind==2 or a["width"]<6),(i,a,name,z["lit"]))
            if kind<2:
                counts["observed"]+=1;counts["observed_starts"]+=z["lit"]
                if a["width"]<6:
                    counts["short"]+=1;counts["short_starts"]+=z["lit"]
                    need([z[k] for k in ("primary","left","right")]==[route(w)]*3,"old channels")
            counts[family]+=1;counts[family+"_starts"]+=z["lit"]
        if tag=="late" and name=="panel":
            need(z["lit"]==int(a["at"]+(0 if a["fast"] else 2.5)>920),(key(a),rx,z["lit"]))
        counts["total"]+=1;counts["samples"]+=len(trace)
        need(key(a) not in cases_,"trace key")
        cases_[key(a)]=z;z=None;trace=[]
    need(done and len(cases_)==len(items),"coverage")
    return dict(counts),cases_
def compare(sets):
    for w in (1,2):
        def case(k,n="panel"):return sets[n][1][f"{w}/{k}"]
        for key,yes in {"clean":1,"electrical":0,"light":0,"blind_optics":0,"hidden":1,"swap":1,
          "panel_power":0,"cut":0,"stuck":1,"reconnected":0,"too_late":1,"writing":0,"owner":0,
          "reset":0,"held":0,"tap":0,"disabled":0,"duplicate":0,"before_arm":1,"after_arm":0}.items():
            z=case(key);need(z["lit"]==yes,(w,key,yes,z["lit"]))
        for scene,control in (("light","previous"),("light","after"),("light","current"),
           ("electrical","count"),("blind_optics","optic"),("light","live"),("no_memory","poll")):
            need(case(scene,control)["lit"] and not case(scene)["lit"],(w,scene,control))
        need(not case("no_memory","live")["lit"] and case("too_late","live")["lit"],"live pulse")
        for mode in ("panel","live"):
            need(case("late/919/1",mode)["lit"]==0 and case("late/919/0",mode)["lit"]==1,"arrival")
        need(case("late/918/0")["lit"] and not case("late/917/0")["lit"],"last transition")
        need(case("writing")["writes"]==1 and case("owner")["writes"]==4,"spending")
        need(case("reference","one")["lit"]==0 and case("reference")["lit"],"reference change")
        clean=case("clean")["rows"]
        omit=lambda q,which:[[v for j,v in enumerate(row) if j not in which] for row in q]
        need(omit(clean,{3})==omit(case("hidden")["rows"],{3}),"post-tap histories")
        # At the wire, a different lamp, darkness, two lamps and two
        # nuisance trips share one complete sampled history.
        witnesses=[case(k) for k in ("electrical","dark","double","current_noise","optic_noise")]
        need(len({q["face"] for q in witnesses})==4,"distinct physical histories")
        exposed=lambda z:(z["drop"],z["receive"],omit(z["rows"],{3,4,5}))
        need(all(exposed(q)==exposed(witnesses[0]) for q in witnesses[1:]),"same break")
        for name in ("previous","after"):
            need(omit(case("clean",name)["rows"],{3,4,5})==omit(case("light",name)["rows"],{3,4,5}),"no new inputs")
        need(omit(clean,{19})==omit(case("swap")["rows"],{19}) and clean!=case("swap")["rows"],"helper")
def main(out):
    out.mkdir();items=list(cases());v=vectors(items);stats={}
    print(len(items),"scenarios",flush=True)
    with tempfile.TemporaryDirectory(prefix="across-") as wd:
        d=Path(wd);fs=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(v)
        for k,n in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","gap_trial",f"-Pgap_trial.KIND={k}","-o","sim",*fs)
            log=execute(d,"vvp","sim",timeout=126)
            (out/(n+".txt")).write_text(log)
            stats[n]=parse(log,items,n)
            print(n,stats[n][0],flush=True)
        compare(stats)
        save(out/"results.json",dict(inputs=pins(d,fs+["events.txt"]),stats={k:z[0] for k,z in stats.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
