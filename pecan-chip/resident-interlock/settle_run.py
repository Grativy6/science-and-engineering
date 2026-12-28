"""Timed full-reader traces. A transport model drives inputs. No emission truth or age goes into the gate."""
from settle_root import *
from ink_cases import route
from light_run import vectors,COLUMNS as LIGHT_COLUMNS
from collections import Counter
from itertools import product
import click_run,light_run
GRID_DELAYS=((1,3,5),(2,3,5),(5,5,5),(0,0,0))
STORIES=("clean","held","last_slot","post_only","early_tap","alias","veto","swap","reboot","pause1","pause2",
         "lost_health","late_vote","expired","slow","blind","fresh","brief","two_clicks","one_stuck","arm","unstable","catch_up","writing")
EXTRA="pre when_sampled first_agreement first_ready captured invalidated".split()
def fixture():
    s=light_run.fixture().replace("module light_trial","module settle_trial")
    s=change(s,"    light_reader #(.KIND(KIND)) dut(.*);","""    wire settled,at_press,pending_check,deliver,agree;
    settled_reader #(.KIND(KIND)) dut(.pending(pending_check),.*);
    integer pre,when_sampled,agreed,first_ready,captured,invalidated;
    reg old_ready,post,before_deliver;
    reg [5:0] prior_face,prior_l,prior_r;
    reg covered;""")
    s=change(s,"at=-1;lit_card=0;","at=-1;pre=-1;when_sampled=-1;agreed=-1;first_ready=-1;captured=-1;invalidated=-1;lit_card=0;")
    s=change(s,"                    if(next_button && !button && at<0 && run)begin","""                    prior_face=face;prior_l=optic_l;prior_r=optic_r;
                    if(agree && agreed<0 && instant>=480)agreed=instant;
                    if(next_button && !button && at<0 && run)begin
                        pre=settled;""")
    s=change(s,"                    if(clock_edge)begin","""                    old_ready=settled;post=pending_check;before_deliver=deliver;covered=agree;
                    if(at==instant)captured=at_press;
                    if(clock_edge && next_button && when_sampled<0)when_sampled=instant;
                    if(at>=0 && !agree && invalidated<0)invalidated=instant;
                    if(clock_edge)begin""")
    s=change(s,"                    if(recorded && first_seen<0)begin", """                    if(settled && first_ready<0)first_ready=instant;
                    if(recorded && first_seen<0)begin""")
    # All trace fields are shared by installed and instrumented versions.
    f="t idx instant clock_edge before_show prior_face before_seen prior_l prior_r button covered old_ready settled at_press post before_deliver before_vote recorded card unanimous duplicate strobe raw lamp draft reader_step".split()
    s=s[:s.index('                    if(trace)$display')]+('                    if(trace)$display("view'+' %0d'*len(f)+'",'+','.join(f)+');\n')+s[s.index('                    clk=0;#2;prior_time=instant;'):]
    s=change(s,'                if(lit!=rises)', '                $display("guard %0d %0d %0d %0d %0d %0d %0d",t,pre,when_sampled,agreed,first_ready,captured,invalidated);\n                if(lit!=rises)')
    return s
def ceil_tick(q):return ((q+19)//20)*20
def drive(w,key,press=530,on=481,hold=0,width=0,delta=(1,3,5),form=0,changed=None,keep=False):
    a=route(w);other=route(3-w)
    if changed is None:changed=press-width+1
    if key=="held":press=510;hold=66
    if key=="last_slot":press=539;width=1;changed=539;delta=(2,3,5)
    if key=="post_only":width=1;changed=549
    if key=="arm":on=515;press=522;hold=56
    if key=="brief":width=1;changed=507
    if key=="fresh":press=550;width=1;changed=507
    if key=="late_vote":press=599
    if key=="expired":press=601
    if key=="slow":on=481;press=559;delta=(35,35,35);width=1;changed=559
    if key=="catch_up":width=1;changed=559;delta=(2,3,5)
    if key=="writing":width=1;changed=624;delta=(2,3,5)
    if key=="blind":width=1;changed=press
    if key=="one_stuck":press=539;changed=539;width=1
    def light(t):
        if t<on or t>=1041:return 0
        if changed<=t<changed+width:return [other,0,other|a][form]
        return a
    def measure(t,i):
        if key=="blind" or (key=="one_stuck" and i==0):return a if on<=t-delta[i]<1041 else 0
        return light(t-delta[i])
    end=press+hold if hold else ceil_tick(press)+1
    if key=="early_tap":end=press+1
    original={t:d for t,c,d in click_run.events(w,a,10,"hold") if c}
    event_rows=[];last=None
    for t in range(0,1181):
        step=t in original
        if not step and not 480<t<=659:continue
        d=original[(t//20)*20].copy()
        d.update(button=int(press<=t<end or (key=="two_clicks" and 553<=t<555)),
                 reader_step=int(step),right_id=14 if key=="alias" else 5,ref_ok=1)
        # Do not splice the driven sensors back to an instantaneous
        # copy of show at tick 33. Keep the same transport path throughout.
        d.update(extinguish=63,illuminate=light(t),broken=7,
                 bad_primary=measure(t,0),bad_l=measure(t,1),bad_r=measure(t,2))
        if key=="reboot" and t in (549,550):d["main_ok"]=0
        if key=="lost_health" and t==551:d["ref_ok"]=0
        if key=="unstable" and t==548:d["invalid"]=4
        if key=="swap" and t>=press:d["helper"]=1-d.get("helper",0)
        if key=="veto" and t==920:d["owner_live"]=0
        if key in ("pause1","pause2") and t==(540 if key=="pause1" else 560):d["reader_step"]=0
        drive=(d["button"],d.get("illuminate"),d.get("bad_primary"),d.get("bad_l"),d.get("bad_r"),
               d.get("main_ok",1),d.get("ref_ok",1),d.get("invalid",0))
        if step or drive!=last or (keep and 480<t<=624):event_rows.append((t,int(step),d))
        last=drive
    actual_age=0
    while light(press-actual_age)==a:actual_age+=1
    info=dict(person=w,kind=key,press=press,on=on,until=end,loss=width,changed=changed,form=form,lag=list(delta),
              actual=light(press),prior=actual_age-1)
    return info,event_rows,int(keep)
def cases():
    for w in (1,2):
        for key in STORIES:yield drive(w,key,keep=True)
        for at in range(551,636):
            yield drive(w,"sweep",press=530,width=1,delta=(2,3,5),changed=at)
        for t,span,d,i in product((521,525,530,535,539),range(1,8),GRID_DELAYS,range(3)):
            yield drive(w,"flash",press=t,width=span,delta=d,form=i)
        for on in range(481,521):
            ready=ceil_tick(on+5)+20
            for offset in (-3,-1,1,3,10,19):
                yield drive(w,"start",press=ready+offset,on=on,hold=53 if offset<0 else 0)
        for press in [t for t in range(501,621) if t%20]:
            yield drive(w,"window",press=press)
def parse(log,items,mode):
    stats=Counter();scenes={};trials=[];pins_=[];done=False;rec=None
    for line in log.splitlines():
        v=line.split()
        if not v:continue
        if v[0]=="PASS":need(int(v[1])==len(items),"truncated");done=True
        if v[0]=="view":
            i,j,*a=map(int,v[1:]);need(i==len(trials) and j==len(pins_) and len(a)==24,"rows")
            pins_.append(a)
        if v[0]=="end":
            i,*fields=map(int,v[1:]);need(i==len(trials) and rec is None,"id")
            rec=dict(zip(LIGHT_COLUMNS,fields,strict=True))
        if v[0]!="guard":continue
        i,*fields=map(int,v[1:]);need(i==len(trials) and rec is not None,"guard")
        rec.update(dict(zip(EXTRA,fields,strict=True)))
        args,seq,keep=items[i];key=args["kind"];w=args["person"];t=args["press"];r=rec
        need(len(pins_)==len(seq)*keep and r["at"]==t and r["lit"]==r["rises"]<=1 and r["votes"]<=1,(i,"sampling"))
        if r["lit"]:need(r["votes"]==1 and r["writes"]==4 and r["bank"]==(15 if w==1 else 113)
               and sum(step and row["reader_step"] for time,step,row in seq if r["vote"]<time<=r["start"])==18,(mode,i,"lamp",key,r))
        if mode=="guard":
            if r["votes"]:
                need(r["pre"] and r["captured"] and r["vote"]==ceil_tick(t)+20 and r["when_sampled"]==ceil_tick(t),(i,"timing",r))
                if key not in ("blind","slow"):need(args["prior"]>=20,(i,args,r))
            if key=="sweep":
                need(not r["lit"] and r["votes"]==int(args["changed"]+2>560),(i,"post",args,r))
                if args["changed"]+2<=600:need(r["writes"]==0,(i,"stop before write",r))
            if key=="flash":
                need(not r["lit"] and not r["votes"] and not r["writes"] and r["face"]==args["actual"],(i,key,r))
            if key=="start":
                limit=ceil_tick(args["on"]+5)+20;ok=t>limit
                need(r["first_ready"]==limit and r["pre"]==ok and r["votes"]==ok and r["lit"]==ok,(i,key,limit,args,r))
            if key=="window":
                ok=520<t<600
                need(r["votes"]==ok and r["lit"]==ok,(i,"window",args,r))
            if keep:
                active=key in ("clean","swap","fresh","late_vote","blind")
                need(r["lit"]==active,(i,"story",key,r))
                if key in ("slow","catch_up"):need(r["votes"] and not r["writes"] and r["bank"]==0,key)
                if key=="writing":need(r["votes"] and r["writes"]==1 and r["bank"]!=0,key)
                if key=="veto":need(r["writes"]==4 and r["votes"] and not r["lit"],key)
                if key in ("held","last_slot","early_tap","brief","post_only","unstable","arm","expired","pause1","pause2","alias","two_clicks","lost_health","one_stuck","reboot"):
                    need(not r["votes"] and not r["writes"],(key,r))
        if keep:
            for j,(x,row) in enumerate(zip(seq,pins_,strict=True)):
                need(row[0]==x[0] and row[1]==x[1] and row[7]==x[2]["button"],("pins",i,j))
            scenes[f"{w}/{key}"]=dict(id=i,**r,trace=pins_)
        stats[key+"/count"]+=1;stats[key+"/starts"]+=r["lit"];stats[key+"/votes"]+=r["votes"]
        stats["histories"]+=1;stats["detailed"]+=len(pins_)
        trials.append(r);rec=None;pins_=[]
    need(done and len(trials)==len(items) and len(scenes)==2*len(STORIES),"coverage")
    return dict(stats),scenes,trials
def compare(variants):
    for w in (1,2):
        pick=lambda n,m="guard":variants[m][1][f"{w}/{n}"]
        for tag,bad in (("held","level"),("last_slot","before"),("last_slot","poll"),("brief","request"),
                        ("brief","short"),("one_stuck","before")):
            need(not pick(tag)["lit"] and pick(tag,bad)["lit"],("control",tag,bad,pick(tag,bad)["lit"]))
        clean=pick("clean");swap=pick("swap")
        need(clean["start"]==920 and pick("clean","prior")["start"]==900,"price")
        need(clean["bank"]==pick("veto")["bank"] and pick("late_vote")["vote"]==620,"final")
        need([x[:22]+x[23:] for x in clean["trace"]]==[x[:22]+x[23:] for x in swap["trace"]]
            and clean["trace"]!=swap["trace"],"helper")
        drop_truth=lambda r:[x[:3]+x[4:] for x in r["trace"]]
        need(drop_truth(clean)==drop_truth(pick("blind")),"missing event")
        for tag in ("slow","catch_up","writing"):
            need(pick(tag,"expire")["lit"] and not pick(tag)["lit"] and pick(tag)["votes"],tag)
        need(pick("blind")["face"]!=route(w) and pick("blind")["lit"],"all three missed")
        need(pick("slow")["face"]!=route(w) and pick("slow")["votes"],"late report")
def main(out):
    out.mkdir();items=list(cases());variants={}
    print(len(items),"histories",flush=True)
    with tempfile.TemporaryDirectory(prefix="settle-gate-") as td:
        d=Path(td);fs=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items))
        for k,name in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","settle_trial",f"-Psettle_trial.KIND={k}","-o","sim",*fs)
            log=execute(d,"vvp","sim",timeout=95);(out/(name+".txt")).write_text(log)
            variants[name]=parse(log,items,name)
            s=variants[name][0]
            print(name,"flash",s["flash/starts"],"start",s["start/starts"],"window",s["window/starts"],flush=True)
        compare(variants)
        save(out/"results.json",dict(inputs=pins(d,fs+["events.txt"]),stats={n:r[0] for n,r in variants.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
