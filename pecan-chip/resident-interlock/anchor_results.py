"""Verify the placement [0..127], cold-restart and connector evidence."""
from anchor_root import *
from writer_results import TOOLS,get
from edge_results import signature
import anchor_run as sim,anchor_proof as formal,anchor_bound as bound
import json,subprocess as sp

def check(root=ROOT):
    data=bound.count()
    need(get(root/"bound.json")==data,"independent count")
    items=list(sim.plans())
    seq=sim.parse(text(root/"trial/pins.txt"),items)
    summary,trace=sim.score(items,seq)
    report=get(root/"trial/scores.json")
    need(report["inputs"]==signature(lambda d:assemble(d,None),
        {"trial.sv":sim.fixture(),"commands.txt":sim.vectors(items)}),"sweep pins")
    need(report["result"]==json.loads(json.dumps(summary)) and summary["safe"]==
        [r["local"] for r in data["rows"] if r["prevent"]],"placements")
    need([q["local"] for q in data["rows"] if q["prevent"] and q["same_connector"]]==[126,127],"connector")
    need(not any(q["n"]<6 and q["prevent"] and q["known_start"] for q in data["rows"]),"name")
    audit=get(root/"proof/proof.json");cost=get(root/"gates/price.json")
    need(audit["engine"]==cost["engine"] and formal.model()==text(root/"proof/monitor.sv"),"monitor")
    need(audit["inputs"]==signature(lambda d:[n for n in assemble(d) if n!="sealed_ink.sv"],
             {"monitor.sv":formal.model()}),"proof versions")
    for (n,m,t,induct),r in zip(formal.TASKS,audit["checks"],strict=True):
        s=text(root/"proof"/(n+".txt"))
        need((n,m,t)==(r["name"],r["mask"],r["test"]) and "Status = "+str(int(induct)) in s,n)
        if induct:need(r["frame"] is None and "Property proved" in s and "Verification of invariant" in s,n)
        else:need("asserted in frame "+str(r["frame"]) in s,n)
    prices={}
    for name,m in LAYOUTS.items():
        label=str(m)
        fixed=list(sim.plans([m]))
        need(cost["versions"][name]==signature(lambda d:assemble(d,m),
             {"trial.sv":sim.fixture(),"commands.txt":sim.vectors(fixed)}),name)
        reports=[r for r in cost["rows"] if r["layout"]==name]
        need([r["rev"] for r in reports]==[False,True] and reports[0]["transcript"]==reports[1]["transcript"],name)
        indices=[j for j,(_,k,_,_) in enumerate(items) if k==m]
        local=[seq[j] for j in indices]
        refs=sim.score(fixed,local)[0]
        # Regenerate the entire logged pin projection with per-mask IDs.
        lines=[]
        for i,r in enumerate(local):
            for j,row in enumerate(r["rows"]):lines.append(" ".join(map(str,["row",i,j,*row])))
            lines.append(" ".join(map(str,["end",i,m,r["votes"],r["commands"],r["starts"],r["starts"],r["first"],
                       r["again"],r["kept"],r["final"],r["card1"],r["card2"]])))
        lines.append("PASS "+str(len(fixed)))
        for r in reports:
            need(r["pins"]==dict(trial_mask=0,inside_read=m,inside_set=m,card_read=127^m,
                    card_set=127^m,card_label=0 if m==127 else 255),"physical wiring")
            need(r["tests"]==len(fixed) and r["transcript"]==digest("\n".join(lines)),"mapped pins")
            need(r["result"]==json.loads(json.dumps(refs)) and r["counts"]["ff"]==59,"matched")
        prices[label]=[[r["counts"][k] for k in ("ff","cells","area")] for r in reports]
    every=[]
    for j,((key,mask,_,_),rec) in enumerate(zip(items,seq,strict=True)):
        if key[0]!="sweep":continue
        dst,loss=key[1:3]
        need(len(every)==mask*10+(dst-1)*5+(loss+1),"placement indexing")
        every.append([j,rec["kept"],rec["starts"],rec["votes"],rec["commands"]])
    for who,ex in enumerate(data["triple"][:2],1):
        need(trace[f"55/{who}/fresh/0"]["kept"]==ex[2],"same observation")
    stats=summary["totals"]
    need(len(every)==1280 and stats["twice"]==592,"sweep count")
    print("PASS",stats,"17 placements, 1 inductive property, 4 witnesses and 10 mapped test sets")
    return dict(prices=prices,counts=data["counts"],triple=data["triple"],every=every,
       placements=[[int(q[k]) for k in ("prevent","known_start","with_blank","same_connector")] for q in data["rows"]])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="row-rebuild-") as tmp:
        d=Path(tmp)
        save(d/"bound.json",bound.count())
        for prog,name,limit in (("anchor_run","trial",106),("anchor_proof","proof",490),("anchor_price","gates",290)):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(prog+".py"),d/name],
                   cwd=HERE,check=True,timeout=limit)
        need(check(d)==check(),"new data")
        for f in ("trial/pins.txt","trial/scores.json","proof/proof.json","gates/price.json"):
            if f.endswith(".txt"):
                need((d/f).read_bytes()==(ROOT/f).read_bytes(),f)
                continue
            x,y=get(d/f),get(ROOT/f)
            need(x==y,f)
            if text(d/f)!=text(ROOT/f):
                if f=="gates/price.json":
                    fields=[k for k in x["rows"][0]["boundary"] if any(isinstance(a["boundary"][k],dict)
                       and list(a["boundary"][k])!=list(b["boundary"][k]) for a,b in zip(x["rows"],y["rows"],strict=True))]
                    print("Equal field values with different dictionary order",fields)
                else:print("Equal JSON objects",f)
        print("PASS clean runs, source pins, AIGs, mapped transcripts and counts")
def page():
    src=text(HERE/"anchor.in");style=text(HERE/"wire.in")
    block=style[style.index("<style>"):style.index("</style>")+8]
    need(src.count("__DATA__")==1 and src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("anchor_results.py [--all | --write]")
    html=page();p=HERE/"What-Has-to-Stay.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"page drift")
    print("PASS",p.name,len(html.encode()),"bytes")
