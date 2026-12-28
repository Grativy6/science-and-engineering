"""Audit circuit receipts and build the offline frame comparison."""
import json,subprocess as sp
from catchup_root import *
from writer_results import get,TOOLS
from edge_results import signature
import catchup_run as sim,catchup_price as price,catchup_proof as proof
KEYS="id first a b vote writes bank start".split()
def checks(base,abc):
    p=get(base/"proof.json")
    need(p["abc"]==abc,"ABC")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);assemble(d)
        cut=proof.cut(d);need(text(base/"cut.sv")==cut,"installed harness")
    need(text(base/"catchup_ce.sv")==proof.clock_enable(),"clock abstraction")
    need(p["inputs"]==signature(assemble,{"catchup_ce.sv":proof.clock_enable(),"catchup_monitor.sv":text(HERE/"catchup_monitor.sv"),"cut.sv":cut}),"assertions")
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
    r=get(root/"trials/summary.json");g=get(root/"gates/cost.json")
    need(r["inputs"]==signature(assemble,{"events.txt":events,"test.sv":sim.fixture()}),"test")
    checks(root/"proofs",g["abc"])
    count=sum(len(s)-1 for _,s in items)
    need(len(items)==2066 and count==578484 and len(g["rows"])==10,"coverage")
    all_modes={};costs={};runs={};detail={}
    for k,n in enumerate(MODES):
        raw=text(root/"trials"/(n+".txt"))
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
            expect=dict(button=27,clk=71 if k==0 else 68 if k==1 else 70)
            if n!="plain":expect.update(tx_beat=2,rx_beat=7 if k==0 else 6)
            else:expect.update(rx_beat=1)
            need(structure["clocks"]==expect and v["price"]["ff"]==sum(expect.values()),"storage")
            need(structure["rx"]==[1,1],"input")
            need(all(set(structure["links"][x])=={"send","wire_out"} for x in ("drive_tap","pickup")),"tap")
            costs[n].append([v["price"][x] for x in ("ff","cells","area")])
        for tag,z in rows.items():
            # The last four fields are the two pin words and whether
            # this version actually passed the link at the two decisions.
            p,q=z["pins"][1],z["pins"][5]
            runs.setdefault(tag,[]).append([z[x] for x in KEYS]+[p[5],q[5],p[18],q[18]])
            if not k:detail[tag]=[[v[p] for p in (3,4,5,10,8,17,18,19,20,21,22)] for v in z["pins"]]
    sim.compare(all_modes)
    need(len(detail)==2066 and all(len(v)==5 for v in runs.values()),"stories")
    earlier(all_modes["now"][1])
    print("PASS 10,330 trials, 320 prior outcomes, 4 proofs, 9 controls and witnesses, 10 mapped replays")
    return dict(runs=runs,detail=detail,modes=MODES,stats=r["stats"],costs=costs)
def earlier(rows):
    # Match the previous lab's actual recorded travel trials, including
    # healthy links, both recipients and the after-decision controls.
    old=sim.prev
    sample=old.parse(text(old.ROOT/"run/live.txt"),list(old.cases()),"live")[1]
    paired=0
    for tag,r in sample.items():
        if "/travel/" not in tag:continue
        w,_,speed,j,t=tag.split("/")
        z=rows[f"{w}/grid/{speed}/{j}/920/{t}"]
        need(all(z[u]==r[u] for u in ("start","writes","vote","bank","rises","first")) and
             r["rx"]==z["pins"][1][5],("original",tag))
        paired+=1
    need(paired==320,"earlier trials")
def rebuild():
    with tempfile.TemporaryDirectory(prefix="catchup-rebuild-") as tmp:
        d=Path(tmp)
        for script,bucket,limit in [("catchup_run","trials",330),("catchup_proof","proofs",148),("catchup_price","gates",780)]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/bucket,
                    *([d/"trials"] if bucket=="gates" else [])],cwd=HERE,check=True,timeout=limit)
        need(verify(d)==verify(),"data drift")
        for p in ("trials/summary.json","proofs/proof.json","gates/cost.json"):
            need(get(d/p)==get(ROOT/p),p)
        for n in MODES:
            f="trials/"+n+".txt";need((d/f).read_bytes()==(ROOT/f).read_bytes(),n)
        print("PASS recompiled reader, raw pin logs, symbolic obligations, mapped structures and stream comparison")
def page():
    src=text(HERE/"catchup.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:
        rebuild()
        sp.run([sys.executable,"-B",HERE/"catchup_onset.py","--all"],cwd=HERE,timeout=160,check=True)
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("catchup_results.py [--all | --write]")
    else:
        from catchup_onset import verify as onset_check
        onset_check(ROOT/"onset")
    file=HERE/"Wait-for-Both.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
