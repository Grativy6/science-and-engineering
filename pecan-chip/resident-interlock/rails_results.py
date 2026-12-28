"""Audit circuit receipts and build the offline wire tester."""
import json,subprocess as sp
from rails_root import *
from writer_results import get,TOOLS
from edge_results import signature
import rails_run as sim,rails_price as price,rails_proof as proof
KEYS="id first a b vote writes bank start prior rx allow".split()
def checks(base,abc):
    p=get(base/"proof.json")
    need(p["abc"]==abc,"ABC")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);assemble(d)
        cut=proof.cut(d);need(text(base/"cut.sv")==cut,"installed harness")
    need(p["inputs"]==signature(assemble,{"rails_monitor.sv":text(HERE/"rails_monitor.sv"),"cut.sv":cut}),"assertions")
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
    r=get(root/"run/summary.json");g=get(root/"gates/cost.json")
    need(r["inputs"]==signature(assemble,{"events.txt":events,"test.sv":sim.fixture()}),"test")
    checks(root/"proofs",g["abc"])
    count=sum(len(s)-1 for _,s in items)
    need(len(items)==766 and count==267336 and len(g["rows"])==6,"coverage")
    all_modes={};costs={};runs={};detail={}
    for k,n in enumerate(MODES):
        raw=text(root/"run"/(n+".txt"))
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
            if k!=2:expect.update(tx_beat=2,rx_beat=6)
            else:expect.update(rx_beat=1)
            need(structure["clocks"]==expect and v["price"]["ff"]==sum(expect.values()),"storage")
            need(structure["rx"]==[1,1],"input")
            need(all(set(structure["links"][x])=={"send","wire_out"} for x in ("drive_tap","pickup")),"tap")
            costs[n].append([v["price"][x] for x in ("ff","cells","area")])
        for tag,z in rows.items():
            runs.setdefault(tag,[]).append([z[x] for x in KEYS])
            if not k:
                detail[tag]=[[v[p] for p in (3,4,5,10)] for v in z["pins"]]
    sim.compare(all_modes)
    need(len(detail)==766 and all(len(v)==3 for v in runs.values()),"stories")
    # Read actual first alarms and localization separately in the last-edge cases.
    for meta,_ in items:
        if meta["scene"] not in ("edge","halt") or meta["at"]!=920:continue
        z=all_modes["live"][1][meta["key"]]
        wire=meta["jam"][0].lower()
        diagnostic=925 if meta["jam"] in ("A1","B0") else 930
        if meta["scene"]=="halt":diagnostic=-1
        need(z[wire]==diagnostic and z["b" if wire=="a" else "a"]<0,"localization")
        need(z["first"]==(920 if z["rx"] in (0,3) else diagnostic),"alarm timing")
        need(z["lit"]==(z["rx"]==2),"decision")
    print("PASS 2,298 integrated runs, 400 persistent faults, 3 proofs, 9 witnesses and controls, 6 cell replays")
    return dict(runs=runs,detail=detail,keys=KEYS,modes=MODES,stats=r["stats"],costs=costs)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="rails-rebuild-") as tmp:
        d=Path(tmp)
        for script,bucket,limit in [("rails_run","run",173),("rails_proof","proofs",148),("rails_price","gates",380)]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/bucket,
                    *([d/"run"] if bucket=="gates" else [])],cwd=HERE,check=True,timeout=limit)
        need(verify(d)==verify(),"data drift")
        for p in ("run/summary.json","proofs/proof.json","gates/cost.json"):
            need(get(d/p)==get(ROOT/p),p)
        for n in MODES:
            f="run/"+n+".txt";need((d/f).read_bytes()==(ROOT/f).read_bytes(),n)
        print("PASS recompiled reader, raw pin logs, symbolic obligations, mapped structures and stream comparison")
def page():
    src=text(HERE/"rails.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("rails_results.py [--all | --write]")
    file=HERE/"Opposite-Day.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
