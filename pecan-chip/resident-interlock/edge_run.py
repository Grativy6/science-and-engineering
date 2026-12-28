"""Compare an always-clocked outlet with paused reader progress in the actual seven-cell design."""
from edge_root import *
from lamp_events import inputs as original,vectors,FIELDS
from lamp_run import parse,summarize
from ceiling_run import stream,waits
from post_run import digest
from copy import deepcopy
def fixture():
    x=text(HERE/"ink_trial.sv")
    x=x[:x.index("    ink_top #")].replace("module ink_trial #(parameter integer W=5,FAULT=0);",
        "module edge_trial #(parameter integer W=7,MODE=0,EXTRA=0);").replace("reg [4:0] corrupt;","reg [6:0] corrupt;")
    s=text(HERE/"lamp_end.svh")
    s=change(s,"supervised_ink #(.MODE(MODE),.EXTRA(EXTRA)) dut(.*);","""wire reader_step=edges[0];
    wire vote;
    wire [4:0] remaining;
    assign expired=real_seen && !remaining;
    assign captured=vote;
    assign window_live=|remaining;
    reg real_seen;
    edge_reader #(.KIND(MODE)) dut(.lamp(visible),.*);""")
    s=change(s,"votes=0;ref_edges=0;","real_seen=0;votes=0;ref_edges=0;")
    s=change(s,"if(edges[1])begin","if(|edges)begin")
    s=change(s,"if(edges[0] && confirm)begin","""if(!edges[0] && |program_bit)$fatal(1,"extra write");
                    if(vote)begin
                        real_seen=1;""")
    s=change(s,"clk=edges[0];ref_clk=edges[1];","clk=|edges;ref_clk=edges[1];")
    s=change(s,"before_light,\n                        window_live,captured,expired,ticket,phase,rises",
             "before_light,\n                        window_live,remaining,expired,ticket,phase,rises")
    s=change(s,"t,i,edges,ctrl_edges,elapsed","t,i,edges[0]?3:edges[1]?2:0,ctrl_edges,elapsed")
    return x+s.replace("DRIVE","{"+",".join(n for n,_ in FIELDS)+"}")
def schedules():
    cases=[]
    # Count consecutive free-clock ticks regardless of reader progress.
    for w in (1,2):
        for extra in (0,3,7,8):
            seq=stream(w,waits((extra,0,0,0),0))
            vote=next(i for i,(name,d) in enumerate(seq) if name=="press")
            act=next(i for i,(name,d) in enumerate(seq) if name=="decision")
            for offset in range(vote-1,act+3):
                for hold in (0,1,5,6,7,10,12,13,14,15,20,32,48):
                    data=[]
                    for i,(_,row) in enumerate(seq):
                        if i==offset:
                            for j in range(hold):data.append({"edges":2,"ref_ok":1,**row})
                        data.append({"edges":3,"ref_ok":1,**row})
                    cases.append(("sweep",(w,extra,offset,hold,"none",vote,act),data,0))
            if extra:continue
            for point in (26,27,31,44,45,46):
                for condition in ("hold","miss","short","owner","other","deny","panel","sensor","replace","enrolled",
                                  "work","ref","no_ref","both","both_owner","both_deny","both_ref","dual_reset","report","power","sample"):
                    gap=13 if condition=="short" else 14 if condition=="miss" else 7 if condition in ("ref","no_ref","owner","deny","other","sample","panel","sensor","enrolled","work","replace") else 40
                    data=[]
                    for i,(_,row) in enumerate(seq):
                        if i==point:
                            for j in range(gap):
                                d={"edges":0 if condition.startswith("both") else 2,"ref_ok":1,**row}
                                if condition=="dual_reset" and j%6==2:d["ref_ok"]=0
                                if condition=="power" and j>=2:d["main_ok"]=0
                                if 1<=j<=2:
                                    if condition in ("owner","both_owner"):d["owner_live"]=0
                                    if condition=="panel":d["panel_ok"]=0
                                    if condition=="replace":d["replace"]=1
                                    if condition=="enrolled":d["enrolled"]=218
                                    if condition=="sensor":d["sensor_ok"]=0
                                    if condition in ("deny","both_deny"):d["deny"]=w
                                    if condition=="other":d["deny"]=3-w
                                    if condition=="work":d["cancel_name"]=1
                                    if condition in ("ref","both_ref"):d["ref_ok"]=0
                                    if condition=="report":d["helper"]^=1
                                    if condition=="sample":d["sample_ok"]=0
                                data.append(d)
                        data.append({"edges":3,"ref_ok":int(not (condition=="no_ref" and i==vote)),**row})
                    cases.append(("story",(w,extra,point,gap,condition,vote,act),data,1))
    return cases
def judge(s,i,cases):
    rows=parse(s,(i,0),cases);stats=summarize(rows,cases);latencies=set()
    for k,((group,meta,stim,keep),r) in enumerate(zip(cases,rows,strict=True)):
        w,extra,pt,gap,which,vote,act=meta
        count=r["start"];press=r["press"]
        if i==0:
            need(count==r["transitions"] and count<=1,(k,meta,"transitions",r["transitions"],count))
            if count:
                age=sum(bool(x["edges"]) for x in stim[press+1:r["first"]+1])
                need(age<=31,(meta,age))
                if group=="sweep":latencies.add(age)
            if group=="sweep":
                blocked=gap if vote<pt<=act else 0
                allowed=(extra<=7 and 18+extra+blocked<=31)
                need(count==r["on"]==int(allowed),(k,meta,allowed,count,r["on"]))
                need(r["bank"]==(0 if extra>7 else 15 if w==1 else 113),("mark",meta,r["bank"]))
                if allowed:need(r["first"]==act+gap*int(pt<=act),"start clock")
            else:
                for a,b in zip(r["pins"],r["pins"][1:]):
                    if a[6] and b[0]:need(not b[6],("stretch",meta))
    if i==0:need(18 in latencies and 31 in latencies and max(latencies)==31,"reachable")
    return rows,stats
def controls(results,items):
    by_key={f"{m[0]}/{m[2]}/{m[4]}":i for i,(g,m,_,_) in enumerate(items) if g=="story"}
    for w in (1,2):
        for pt,c,f,field in [(44,"hold","frozen_timer","start"),(45,"hold","frozen_level","on"),
                             (44,"ref","restart","start"),(45,"both_deny","rebound","transitions")]:
            i=by_key[f"{w}/{pt}/{c}"]
            need(results[f][i][field]>results["island"][i][field],(w,pt,c,f,field))
        for pt,c,starts,high in [(44,"short",1,1),(44,"miss",0,0),(45,"hold",1,1),(45,"both",1,41),
            (45,"both_owner",1,2),(44,"both",1,1),(44,"other",1,1),(44,"owner",0,0),(44,"ref",0,0)]:
            j=by_key[f"{w}/{pt}/{c}"];z=results["island"][j]
            need((z["start"],z["on"])==(starts,high),(w,pt,c,z["start"],z["on"]))
    # Every comparison uses the same transaction generator. No output
    # choice is allowed to change raw emission or the retained word.
    for n,seq in results.items():
        for a,b in zip(seq,results["island"],strict=True):
            need((a["raw_on"],a["press"],a["bank"])==(b["raw_on"],b["press"],b["bank"]),n)
def main(out):
    out.mkdir();items=schedules()
    with tempfile.TemporaryDirectory(prefix="one-last-edge-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"commands.txt").write_text(vectors(items))
        stats={};runs={}
        for i,name in enumerate(MODES):
            execute(d,"iverilog","-g2012","-s","edge_trial",f"-Pedge_trial.MODE={i}","-o","sim",*files)
            log=execute(d,"vvp","sim",timeout=78)
            (out/(name+".txt")).write_text(log)
            runs[name],stats[name]=judge(log,i,items)
            print(name,stats[name],flush=True)
        controls(runs,items)
        save(out/"record.json",dict(files=pins(d,files+["commands.txt"]),totals=stats))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
