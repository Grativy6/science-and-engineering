"""Audit the circuit records and build the offline wire tester."""
import json,subprocess as sp
from pilot_root import *
from writer_results import get,TOOLS
from edge_results import signature
import pilot_pair as pair,pilot_run as sim,pilot_price as price,pilot_proof as proof
KEYS="id first_fault missed_low missed_high vote writes bank start alarm_at_release wire_at_release permit_at_release".split()
def checks(base,abc):
    p=get(base/"proof.json")
    need(p["abc"]==abc,"ABC")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);assemble(d)
        cut=proof.cut(d);need(text(base/"cut.sv")==cut,"installed harness")
    need(p["inputs"]==signature(assemble,{"pilot_monitor.sv":text(HERE/"pilot_monitor.sv"),"cut.sv":cut}),"assertions")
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
    r=get(root/"runs/results.json");g=get(root/"gates/cost.json")
    need(r["inputs"]==signature(assemble,{"events.txt":events,"test.sv":sim.fixture()}),"test")
    checks(root/"proofs",g["abc"])
    count=sum(len(s)-1 for _,s,_ in items)
    need(len(items)==1084 and count==290110 and len(g["rows"])==8,"coverage")
    all_modes={};costs={};runs={};detail=set()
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
            expect=dict(button=27,clk=68)
            if k:expect.update(tx_beat=2,rx_beat=5)
            need(structure["clocks"]==expect and v["price"]["ff"]==sum(expect.values()),"storage")
            need(structure["rx"]==[1,int(k==3)],"input")
            need(all(set(structure["links"][x])=={"send","wire_out"} for x in ("drive_tap","pickup")),"tap")
            costs[n].append([v["price"][x] for x in ("ff","cells","area")])
        for tag,z in rows.items():
            runs.setdefault(tag,[]).append([z[x] for x in KEYS])
            if z["pins"]:detail.add(tag)
    sim.compare(all_modes)
    need(len(detail)==50 and all(len(v)==4 for v in runs.values()),"stories")
    print("PASS 4 paired controls, 4,336 circuit trials, 3 link proofs, 2 installed checks, 13 witnesses and controls, 8 mapped replays")
    return dict(twins=pair.audit(root),runs=runs,keys=KEYS,modes=MODES,stats=r["stats"],costs=costs)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="pilot-rebuild-") as tmp:
        d=Path(tmp)
        for script,bucket,limit in [("pilot_pair","twins",54),("pilot_run","runs",173),("pilot_proof","proofs",148),("pilot_price","gates",380)]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/bucket,
                    *([d/"runs"] if bucket=="gates" else [])],cwd=HERE,check=True,timeout=limit)
        need(verify(d)==verify(),"data drift")
        for p in ("twins/pair.json","runs/results.json","proofs/proof.json","gates/cost.json"):
            need(get(d/p)==get(ROOT/p),p)
        for n in MODES:
            f="runs/"+n+".txt";need((d/f).read_bytes()==(ROOT/f).read_bytes(),n)
        print("PASS recompiled reader, raw pin logs, symbolic obligations, mapped structures and stream comparison")
def page():
    src=text(HERE/"pilot.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("pilot_results.py [--all | --write]")
    file=HERE/"Say-No-First.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
