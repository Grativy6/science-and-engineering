"""Check raw observations, independently measured costs and the first transition."""
from click_root import *
from writer_results import get,TOOLS
from edge_results import signature
import json,subprocess as sp
import click_run as lab,click_proof as formal,click_price as price
def verify(base=ROOT):
    items=list(lab.cases());v=lab.vectors(items);runs={};costs={}
    series=get(base/"verified/records.json")
    checks=get(base/"guard/reports.json");maps=get(base/"gates/results.json")
    need(series["inputs"]==signature(assemble,{"test.sv":lab.fixture(),"events.txt":v}),"drive")
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=assemble(d)
        src={n:digest(text(d/n)) for n in files}
        need(formal.cut(d)==text(base/"guard/cut.sv"),"cut")
        need(checks["inputs"]==src|{"click_monitor.sv":sha(HERE/"click_monitor.sv"),
            "cut.sv":digest(formal.cut(d))},"proof versions")
    for name in MODES:
        s=text(base/"verified"/(name+".txt"))
        metrics,runs[name]=lab.score(s,name,items)
        need(metrics==series["stats"][name],name)
    lab.compare(runs)
    need(checks["abc"]==maps["abc"],"ABC")
    for task,r in zip(formal.TASKS,checks["checks"],strict=True):
        mode,test=task;key=f"{mode}-{test}"
        rep=text(base/"guard"/(key+".txt"))
        need(r["name"]==key,key)
        if not test:need("Property proved" in rep and "Status = 1" in rep and r["frame"] is None,key)
        else:need("Status = 0" in rep and f"asserted in frame {r['frame']}" in rep,key)
    for k,want in [(0,"no model found: SUCCESS!"),(4,"model found: FAIL!")]:
        need(want in text(base/f"guard/cut{k}.txt"),"one-step port check")
    for name in price.SET:
        rows=[r for r in maps["rows"] if r["variant"]==name]
        need(maps["inputs"][name]==src|{"mounted.sv":digest(price.top(name)),"test.sv":digest(price.bench()),
                         "events.txt":digest(v)},"source versions")
        need([r["reverse"] for r in rows]==[False,True],name)
        costs[name]=[]
        for r in rows:
            costs[name].append([r["cost"][k] for k in ("ff","cells","area")])
            if name!="base":
                need(r["stats"]==series["stats"][name] and r["trace"]==
                   digest(price.projection(text(base/"verified"/(name+".txt")))),"installed outputs")
            if name=="first":
                need(r["layout"]["clocks"]=={"button":10,"clk":61},"event flops")
            need(r["layout"]["lamp"]==["clk","clk"],"actuation")
            need(all(r["layout"]["helper"][k]==["draft"] for k in ("draft_a","draft_b","helper")),"source")
    # The UI uses recorded summaries at every offset. Include detailed
    # event rows only for the illustrated cases, never interpolate pins.
    summaries={};details={}
    for key,r in runs["first"].items():
        who,what,q,offset=key.split("/");k=what if what not in ("hold","tap") else what+q+"-"+offset
        def summary(x):
            return [x[t] for t in ("seen_at","stamp","valid","card","quality","match","repeat","vote","writes","first","bank","launch")]
        summaries[key]=[r["id"]]+[summary(runs[n][key]) for n in MODES]
        if r["pins"] and (what not in ("hold","tap") or int(q) in (0,1,2,4,8,9,16,32,63)):
            details[key]=[p for p in r["pins"] if p[0]>=460]
    # Full addresses force distinct retained readings, even for invalid
    # or blank panels. Certify direct exact readout across all 64 words.
    for w in [1,2]:
        for off in [2,5,10,14,18]:
            for m in ("hold","tap"):
                stamps=[runs["first"][f"{w}/{m}/{q}/{off}"]["stamp"] for q in range(64)]
                need(stamps==list(range(64)),"raw word")
    need(len(summaries)==1312,"all trials")
    print("PASS 1312 x 6 trajectories, 2 temporal checks, 8 witnesses, 2 write-port cuts and 6 mapped replays")
    return dict(names=list(MODES),data=summaries,details=details,cost=costs)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="at-the-click-") as wd:
        root=Path(wd)
        for script,target,limit in (("click_run","verified",150),("click_proof","guard",165),("click_price","gates",250)):
            extra=[root/"verified"] if script=="click_price" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),root/target,*extra],
                cwd=HERE,check=True,timeout=limit)
        need(verify(root)==verify(),"evidence replay")
        for k in ["verified/records.json","guard/reports.json","gates/results.json"]:
            need(get(ROOT/k)==get(root/k),k)
        for n in MODES:
            p="verified/"+n+".txt";need(text(root/p)==text(ROOT/p),n)
        print("PASS fresh gate maps, first-event proof, clocked I/O and disabled controls")
def page():
    s=text(HERE/"click.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(s.count("__STYLE__")==1 and s.count("__DATA__")==1,"template")
    return s.replace("__STYLE__",block).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("click_results.py [--all | --write]")
    html=page();p=HERE/"At-the-Click.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"viewer drift")
    print("PASS",p.name,len(html.encode()),"bytes")
