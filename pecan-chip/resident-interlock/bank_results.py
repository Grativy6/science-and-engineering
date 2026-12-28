"""Audit the complete private idle-tick experiment. Live builds only with --all."""
from pathlib import Path
import sys,tempfile,subprocess as sp,hashlib,json,re
from bank_source import ROOT,HERE,ORIGINAL,TESTS,need,sha
import bank_source,bank_run,bank_joint,bank_join_run,bank_induct,bank_cost
from review_results import get,text,TOOLS
def normalized(p):return hashlib.sha256(text(p).encode()).hexdigest()
def check(base=ROOT):
    run=get(base/"observe/run.json")
    trace=bank_run.parse(text(base/"observe/transcript.txt"))
    need(run["trace"]==trace,"trace")
    need(run["meta"]["source"]=={p.name:sha(p) for p in ORIGINAL+TESTS+[HERE/"bank_trial.cpp"]},"simulation source")
    joint=get(base/"joined/record.json")
    demo={}
    for k,z in joint["groups"].items():
        need(z==bank_join_run.parse(k,text(base/"joined"/(k+".txt"))),k)
        demo.update(z["rows"])
    need(set(demo)==set("hidden cell visible wrong_bank neighbor quiet fresh silent later".split()),"coverage")
    for n in ("silent","later"):
        need(all(demo[n][s]==demo["fresh"][s] for s in ("token","review","result")),n)
    need(demo["fresh"]["begin"][0]==[1,0,3,0] and demo["silent"]["begin"][0]==[0,9,1,0] and
         demo["hidden"]["begin"][0]==[0,9,3,0] and demo["later"]["begin"][0]==[0,0,3,1],"stimuli")
    need(demo["silent"]["read"]==demo["hidden"]["read"] and
         demo["silent"]["store"]==demo["hidden"]["store"],"same drop")
    for n,r in demo.items():
        finish=r["finish"][0]
        if r.get("token"):
            need(all(x==j for j,(_,x,_,_) in enumerate(r["token"])),n)
        for i in range(3) if "review" in r else []:
            sub=[v[1:] for v in r["review"] if v[0]==i]
            need(len(sub)==12 and [q[0] for q in sub]==list(range(12)),"review ticks")
            need([sum(q[z] for q in sub) for z in [5,6,7]]+[sub[-1][8]]==r["result"][i][1:],"owner outcome")
            for j,ph,card,press,owner,vote,write,effect,word in sub:
                need(press==(j==2 and i!=2) and owner==(not(i==1 and j==4)),"button or veto")
                need(not vote or (ph==3 and card==2 and press and owner and word==0x1401),"approval")
                need(not effect or (j==5 and word==0x21402 and i==0 and effect==2),"unauthorized")
    schedule=get(base/"schedule/proof.json")
    cost=get(base/"cost/cost.json")
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd)
        src=bank_source.generate(d)
        need(all(normalized(d/n)==run["meta"]["build"][n] for n in src),"compiled source")
        trial=text(HERE/"bank_trial.cpp")
        for n in ("hidden","cells"):trial=trial.replace("MEM_"+n.upper(),"bank_probe__DOT__engine__DOT__mem__DOT__"+n)
        need(hashlib.sha256(trial.encode()).hexdigest()==run["meta"]["build"]["bank_trial.cpp"],"probe harness")
        inputs=bank_joint.prepare(d)
        need(all(normalized(d/n)==joint["meta"]["inputs"][n] for n in inputs),"integrated sources")
        trial=text(HERE/"bank_joint.cpp").replace("MEM_HIDDEN","bank_joint__DOT__engine__DOT__mem__DOT__hidden")
        need(hashlib.sha256(trial.encode()).hexdigest()==joint["meta"]["inputs"]["joint.cpp"],"trial harness")
        paths=bank_induct.wrap(d)
        need({n:normalized(d/n) for n in paths}==schedule["inputs"],"scheduler harness")
        need(all(normalized(base/"schedule"/n)==schedule["inputs"][n] for n in ("abstract.sv","cpu.sv")),"saved induction")
        files=bank_cost.generate(d)
        need({n:normalized(d/n) for n in files+["walk.sv"]}==cost["inputs"],"count encoding")
    for part,keys in (("schedule",("reset","step")),("cost",("separate","reset1","reset2","step1","step2"))):
        for label in keys:
            data=text(base/part/(label+".txt"))
            need("SAT proof finished - no model found: SUCCESS!" in data,label)
    need(set(schedule["controls"])=={"mask","row","write","check"},"counterexamples")
    for label in schedule["controls"]:
        need("model found: FAIL!" in text(base/"schedule"/(label+".txt")),label)
    need("PASS 7480" in text(base/"cost/walk.txt"),"reachability")
    prices=cost["sizes"];need(len(prices)==12,"mappings")
    for j,v in enumerate(prices):
        need((v["name"],v["ff"])==[("bank_watcher",15),("bank_watcher",14),("bank_watcher",13),
             ("bank_verify",1),("factors0",0),("factors1",0)][j%6] and v["reverse"]==(j>=6),"price")
    print("PASS two full engine pair comparisons,",sum(a[3] for a in trace["pair"]),"sampled clocks")
    print("PASS nine diagnostic connections, three identical question streams, nine owner reviews, two age-counter proofs")
    print("PASS full-dimension schedule induction, four expected breaks, 7,480 reachable states, 12 maps")
    return dict(demo=demo,trace=trace,price=[[r[k] for k in ("ff","cells","area")] for r in prices])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="idle-slot-") as tmp:
        root=Path(tmp)
        for job,name,limit in (("bank_run","observe",248),("bank_induct","schedule",147),("bank_cost","cost",115),("bank_join_run","joined",585)):
            print("Fresh build",job,flush=True)
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(job+".py"),root/name],cwd=HERE,check=True,timeout=limit)
        need(check(root)==check(),"changed result")
        for p in ("observe/run.json","schedule/proof.json","cost/cost.json","joined/record.json"):
            need(get(ROOT/p)==get(root/p),p)
        print("PASS four clean builds, pin traces and control results reproduced")
def page():
    src=text(HERE/"bank.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("bank_results.py [--all | --write]")
    html=page();f=HERE/"One-Idle-Tick.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
