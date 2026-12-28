"""Full PECAN reader. Physically emitted masks and three reports are separate fixture signals."""
from light_root import *
import click_run
from ink_cases import DEFAULT,route
from collections import Counter
from itertools import product
FIELDS=[(n,w) for n,w in click_run.FIELDS if n not in ("forced_read","sense_value")]+[
    ("extinguish",6),("illuminate",6),("bad_primary",6),("bad_l",6),("bad_r",6),("broken",3),("invalid",3),("right_id",4),("claim_split",1)]
SCENES=("clean","wrong","suspicion","tie","before","after","trade","false_tag","shared","phantom","out","all_lit",
        "missing","none_valid","uncertain","late","swap","duplicate","reset","old","arm","shift")
def fixture():
    x=click_run.fixture().replace("module click_trial","module light_trial")
    x=x[:x.index("    reg [5:0] sense_value;")]+"""    reg reader_step,ref_ok;
"""+text(HERE/"light_fixture.svh")+x[x.index("    wire [5:0] card,lamp;"):]
    x=change(x,"wire recorded,valid_then,matched","wire recorded,matched")
    x=change(x,"click_reader #(.KIND(KIND),.STAGES(STAGES)) dut(.*);","light_reader #(.KIND(KIND)) dut(.*);")
    x=change(x,"reg [127:0] vector;","reg [191:0] vector;")
    x=change(x,"first_seen=-1;stamp=-1;","first_seen=-1;stamp=-1;at=-1;lit_card=0;p=0;q=0;r=0;health=0;expected=0;independent=0;")
    was="{"+",".join("next_button" if n=="button" else n for n,_ in click_run.FIELDS)+"}"
    x=change(x,was,"{"+",".join("next_button" if n=="button" else n for n,_ in FIELDS)+"}")
    x=change(x,"                    button=next_button;","""                    if(next_button && !button && at<0 && run)begin
                        at=instant;lit_card=face;expected=show;
                        p=seen;q=optic_l;r=optic_r;independent=groups[0]!=groups[1];
                        health={optic_valid,sample_ok&&panel_ok};
                    end
                    button=next_button;""")
    x=change(x,"!recorded || !matched || !valid_then || card!=show","!recorded || !matched || !unanimous || card!=show || !separate")
    x=x[:x.index("                    if(trace)$display")]+"""                    if(trace)$display("view %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                        t,idx,instant,clock_edge,before_show,face,before_seen,optic_l,optic_r,button,
                        recorded,card,known,unanimous,duplicate,before_vote,strobe,raw,lamp,draft,quality,reports,separate);
                    clk=0;#2;prior_time=instant;
                end
                $display("end %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                    t,at,lit_card,expected,p,q,r,health,independent,first_seen,stamp,recorded,card,known,unanimous,
                    matched,duplicate,votes,voted_at,commands,wrote_at,raw,lit,start_at,reports,quality,separate,rises);
"""+x[x.index("                if(lit!=rises)"):]
    return x
def scenario(w,kind,face=None,fault=-1,change_id=0):
    aim=route(w);other=route(3-w);mask=face if face is not None else aim
    raw=[None]*3;invalid=0;right=5;fake=0;profile="hold";offset=10
    if kind=="grid":
        if fault>=0:
            raw[fault]=[aim if mask!=aim else other,63^mask,mask][change_id]
            if change_id==2:invalid=1<<fault
    elif kind in ("wrong","tie","before","trade","false_tag","shared","shift"):
        mask=other
        if kind in ("wrong","tie"):raw[0]=aim
        if kind in ("before","trade","false_tag"):raw[1]=aim
        if kind in ("trade","false_tag"):right=14
        if kind=="false_tag":fake=1
        if kind=="shared":raw=[aim]*3
        if kind=="shift":offset=18;raw[0]=aim
    elif kind=="suspicion":raw[0]=other
    elif kind=="after":raw[1]=other
    elif kind=="phantom":
        extras=[k for k in (1,2,4,8,16,32) if k!=aim]
        mask=aim|extras[0];raw[1]=aim|extras[1];raw[2]=aim|extras[2]
    elif kind=="out":mask=0;raw[0]=aim
    elif kind=="all_lit":mask=63;raw[0]=aim
    elif kind=="missing":invalid=4
    elif kind=="none_valid":invalid=7
    elif kind=="uncertain":invalid=6
    elif kind=="late":profile="late_stop"
    elif kind=="swap":profile="swap"
    elif kind=="duplicate":profile="twice";mask=other;raw[0]=aim
    elif kind=="reset":profile="reset_tap";mask=other;raw[0]=aim
    elif kind=="old":profile="early"
    elif kind=="arm":profile="pause"
    if kind=="tie":profile="tap"
    seq=click_run.events(w,aim,offset,profile)
    pressed=500+offset
    for t,edge,d in seq:
        d["right_id"]=right;d["claim_split"]=fake
        if t not in (pressed-1,pressed):continue
        d.update(extinguish=63,illuminate=mask,invalid=invalid,broken=sum((v is not None)<<i for i,v in enumerate(raw)),
                 bad_primary=raw[0] or 0,bad_l=raw[1] or 0,bad_r=raw[2] or 0,sample_ok=int(not invalid&1))
    return seq
def cases():
    for w in (1,2):
        for mode in SCENES:yield (w,mode),scenario(w,mode),1
        for face in range(64):
            for i,j in [(-1,0),*product(range(3),range(3))]:
                yield (w,"grid",face,i,j),scenario(w,"grid",face,i,j),0
def vectors(items):
    need(sum(w for _,w in FIELDS)<=192,"wide vector")
    out=[]
    for n,(k,seq,trace) in enumerate(items):
        out.append(f"{n} {len(seq)} {trace}")
        for t,step,d in seq:
            v=0
            for key,width in FIELDS:
                x=d.get(key,DEFAULT.get(key,0));need(0<=x<1<<width,(key,x))
                v=v<<width|x
            out.append(f"{t} {step} {v:x}")
    return "\n".join(out)+"\n"
def judge(pins,health,separate,mode):
    seen=[v for i,v in enumerate(pins) if health&(1<<i)]
    agreed=separate and len(seen)==3 and len(set(seen))==1
    winner=next((v for v in seen if seen.count(v)>=2),None)
    if mode=="single":winner=pins[0] if health&1 else None
    elif mode=="two":winner=pins[0] if health&3==3 and pins[0]==pins[1] else None
    elif not separate and mode!="labels":winner=None
    elif mode=="bits":
        a,b,c=pins;winner=((a&b)|(a&c)|(b&c)) if health==7 else None
    return winner,bool(agreed)
COLUMNS="at face request primary left right health independent ready stamp recorded result known agreed match duplicate votes vote writes first bank lit start reports quality separate rises".split()
def check(log,mode,items):
    report=Counter();rows=[];done=False;stories={}
    for line in log.splitlines():
        data=line.split()
        if not data:continue
        if data[0]=="PASS":
            need(int(data[1])==len(items),"incomplete");done=True
        if data[0]=="view":
            t,k,*a=map(int,data[1:]);need(t==report["total"] and k==len(rows) and len(a)==21,"fields")
            rows.append(a)
        if data[0]!="end":continue
        i,*values=map(int,data[1:])
        r=dict(zip(COLUMNS,values,strict=True))
        key,seq,keep=items[i];w,case=key[:2];want=route(w)
        need(i==report["total"] and len(rows)==keep*len(seq) and r["lit"]==r["rises"]<=1,(i,"coverage"))
        a,b,c=[r[k] for k in ("primary","left","right")]
        answer,all_three=judge((a,b,c),r["health"],bool(r["independent"]),mode)
        if case!="reset":
            need(r["recorded"] and r["reports"]==(a|(b<<6)|(c<<12)) and
                 r["health"]==r["quality"] and r["independent"]==r["separate"],(i,key,"stored evidence"))
            need(r["known"]==(answer is not None) and r["result"]==(answer or 0) and
                 r["agreed"]==all_three,(i,key,answer,r))
        if r["lit"]:
            need(r["votes"]==1 and r["writes"]==4 and r["bank"]==(15 if w==1 else 113)
                 and r["match"] and answer==want and r["start"]==880,(key,"vote"))
        if mode=="all" and r["writes"]:need(all_three and answer==want and r["request"]==want,key)
        if case=="grid":
            mask,bad,ill=key[2:];correct=mask==want
            need(mask==r["face"] and r["at"]==510 and r["ready"]==540,(key,"source"))
            need(sum(not (r["health"]>>j&1) or q!=mask for j,q in enumerate((a,b,c)))<=1,key)
            if mode in ("all","quorum","labels"):need(answer==mask,(key,"truth"))
            use=all_three if mode=="all" else answer is not None
            active=use and answer==want
            need(r["lit"]==active and r["writes"]==4*int(active),(key,r))
            report["grid"]+=1;report["correct"]+=int(answer==mask)
            report["unknown"]+=int(answer is None);report["wrong"]+=int(answer is not None and answer!=mask)
            report["good_starts"]+=int(r["lit"] and correct)
            report["false_starts"]+=int(r["lit"] and not correct)
        else:
            if case=="reset":need(not r["recorded"] and not r["lit"],key)
            if mode=="all" and case in ("arm","late","duplicate","old","tie","wrong","trade","false_tag","phantom"):
                need(not r["lit"],key)
            stories[f"{w}/{case}"]=dict(r,id=i,rows=rows)
        report["samples"]+=len(rows);report["total"]+=1
        rows=[]
    need(done and report["total"]==len(items) and report["grid"]==1280,"coverage")
    return dict(report),stories
def comparisons(trials):
    for w in (1,2):
        lab=lambda name,mode="all":trials[mode][f"{w}/{name}"]
        clean=lab("clean");fake=lab("shared")
        need(clean["lit"] and fake["lit"] and clean["face"]!=fake["face"],"all wrong")
        # Omit only the true fixture-side light mask. Even the inputs agree.
        without=lambda z:[r[:3]+r[4:] for r in z["rows"]]
        need(without(clean)==without(fake),"indistinguishable")
        need(lab("wrong","single")["lit"] and not lab("wrong")["lit"] and lab("wrong")["result"]==route(3-w),"primary")
        need(lab("suspicion","quorum")["lit"] and not lab("suspicion")["lit"],"choice")
        need(lab("before")["result"]==route(3-w) and not lab("trade")["known"] and lab("trade","labels")["lit"],"swap")
        need(lab("false_tag","quorum")["lit"] and not lab("false_tag")["lit"],"false independence")
        need(not lab("phantom")["known"] and lab("phantom","bits")["lit"],"invented card")
        need(lab("late")["bank"]==clean["bank"] and not lab("late")["lit"],"veto")
        need(lab("tie")["result"]==route(3-w) and not lab("tie")["votes"],"tap")
        need([r[:17]+r[18:] for r in clean["rows"]]==[r[:17]+r[18:] for r in lab("swap")["rows"]]
              and clean["rows"]!=lab("swap")["rows"],"draft")
        x,y=lab("wrong"),lab("after")
        need(x["primary"]==y["primary"] and x["left"]==y["left"] and x["face"]!=y["face"],"two observations")
def main(out):
    out.mkdir();items=list(cases());v=vectors(items);stats={};stories={}
    with tempfile.TemporaryDirectory(prefix="light-run-") as tmp:
        d=Path(tmp);fs=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(v)
        for kind,mode in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","light_trial",f"-Plight_trial.KIND={kind}","-o","sim",*fs)
            log=execute(d,"vvp","sim",timeout=98)
            (out/(mode+".txt")).write_text(log)
            stats[mode],stories[mode]=check(log,mode,items)
            print(mode,stats[mode],flush=True)
        comparisons(stories)
        save(out/"results.json",dict(inputs=pins(d,fs+["events.txt"]),stats=stats))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
