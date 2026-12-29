"""Audit circuit receipts and build the offline lamp comparison."""
import json,subprocess as sp
from atlamp_root import *
from writer_results import get,TOOLS
from edge_results import signature
import atlamp_run as sim,atlamp_price as price,atlamp_proof as proof
def checks(base,abc):
    p=get(base/"proof.json")
    need(p["abc"]==abc,"ABC")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);assemble(d)
        cut=proof.cut(d);need(text(base/"cut.sv")==cut,"installed harness")
    need(p["inputs"]==signature(assemble,{"atlamp_monitor.sv":text(HERE/"atlamp_monitor.sv"),"cut.sv":cut}),"assertions")
    names=[f"beat-{s}-{t}" for s,t in proof.TASKS]+[f"port-{s}-{t}" for s,t in proof.CUTS]
    for n,r in zip(names,p["checks"],strict=True):
        need(r["name"]==n,n);s=text(base/(n+".txt"))
        if n.startswith("port"):
            target="no model found: SUCCESS!" if n.endswith("-0") else "model found: FAIL!"
            need(r["result"]==target and target in s,n)
        elif n.endswith("-0"):
            need("Property proved" in s and "Status = 1" in s and r["frame"] is None,n)
        else:need("Status = 0" in s and f'asserted in frame {r["frame"]}' in s,n)
def verify(root=ROOT):
    items=list(sim.cases());events=sim.vectors(items)
    r=get(root/"runs/summary.json");g=get(root/"gates/cost.json")
    need(r["inputs"]==signature(assemble,{"events.txt":events,"test.sv":sim.fixture()}),"test")
    checks(root/"proofs",g["abc"])
    count=sum(len(s)-1 for _,s in items)
    need(len(items)==1516 and count==424484 and len(g["rows"])==8,"coverage")
    all_modes={};costs={};runs={}
    for k,n in enumerate(MODES):
        raw=text(root/"runs"/(n+".txt"))
        counts,rows=all_modes[n]=sim.parse(raw,items,n)
        need(counts==r["stats"][n] and len(rows)==len(items),n)
        need(g["inputs"][n]==signature(assemble,{"txrx.sv":price.top(k),"bench.sv":price.bench(),"events.txt":events}),"map")
        maps=[v for v in g["rows"] if v["name"]==n]
        need([v["reverse"] for v in maps]==[False,True],n)
        reference=price.stream(raw)[0];costs[n]=[]
        for v in maps:
            need(v["counts"]==counts and v["trace"]==maps[0]["trace"] and
                 v["trace"][0]==reference and v["trace"][2]==count,"gate replay")
            structure=v["structure"]
            expect=dict(button=27,clk=72 if n=="held" else 71,tx_beat=2,rx_beat=7)
            need(structure["clocks"]==expect and v["price"]["ff"]==sum(expect.values()),"storage")
            need(structure["links"]["local_ok"]==([] if n=="old" else ["effects","gate_ok"]),"contact scope")
            need(structure["registered"]==([None,None] if n=="mask" else ["clk","clk"]),"driver")
            need(all(set(structure["links"][x])=={"send","wire_out"} for x in ("drive_tap","pickup")),"tap")
            costs[n].append([v["price"][x] for x in ("ff","cells","area")])
        for tag,z in rows.items():
            q=z["pins"][5]
            run=runs.setdefault(tag,dict(id=z["id"],wire=q[5],drive=q[4],panel=q[3],vote=z["vote"],
                  bank=z["bank"],writes=z["writes"],request=z["asked"],contact=z["contact"],results={}))
            run["results"][n]=[z["gate"],z["lit"],z["edges"]]
    sim.compare(all_modes)
    earlier(items,all_modes["old"][1])
    need(len(runs)==1516 and all(len(v["results"])==4 for v in runs.values()),"stories")
    print("PASS 6,064 outlet trials, 224 earlier cases, 3 proofs, 9 controls and witnesses, 8 gate replays")
    return dict(runs=runs,modes=MODES,stats=r["stats"],costs=costs)
def earlier(items,rows):
    old=sim.prior_run
    gold=old.read(text(old.ROOT/"trials/wait.txt"),list(old.cases()))
    paired=0
    for m,_ in items:
        if m["name"]!="grid" or m["d"]!=0:continue
        key=f'{m["w"]}/grid/{m["speed"]}/{m["jam"]}/940/{m["stop"]}'
        a,b=gold[key],rows[m["key"]]
        need(a["pins"]==b["pins"] and a["first"]==b["alarm"] and all(a[u]==b[u] for u in ("vote","bank","writes","rises","start")),(key,"original"))
        paired+=1
    need(paired==224,"previous")
def rebuild():
    with tempfile.TemporaryDirectory(prefix="atlamp-rebuild-") as tmp:
        d=Path(tmp)
        for script,bucket,limit in [("atlamp_run","runs",330),("atlamp_proof","proofs",148),("atlamp_price","gates",780)]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/bucket,
                    *([d/"runs"] if bucket=="gates" else [])],cwd=HERE,check=True,timeout=limit)
        need(verify(d)==verify(),"data drift")
        for p in ("runs/summary.json","proofs/proof.json","gates/cost.json"):
            need(get(d/p)==get(ROOT/p),p)
        for n in MODES:
            f="runs/"+n+".txt";need((d/f).read_bytes()==(ROOT/f).read_bytes(),n)
        print("PASS recompiled reader, raw pin logs, symbolic obligations, mapped structures and stream comparison")
def page():
    src=text(HERE/"atlamp.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("atlamp_results.py [--all | --write]")
    file=HERE/"At-the-Lamp.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
