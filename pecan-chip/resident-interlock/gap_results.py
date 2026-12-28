"""Generate the gap bench exclusively from the measured circuit outputs."""
from gap_root import *
from writer_results import TOOLS,get
from edge_results import signature
import gap_run as sim,gap_burst as burst,gap_proof as proof,gap_price as price
import json,subprocess as sp
def verify_proofs(base,abc):
    doc=get(base/"proof.json")
    need(doc["abc"]==abc,"solver")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);fs=assemble(d)
        expected={name:sha(d/name) for name in fs}
        need(text(base/"cut.sv")==proof.cut(d),"port test")
        expected.update({"gap_order.sv":sha(HERE/"gap_order.sv"),"cut.sv":digest(proof.cut(d))})
    need(expected==doc["inputs"],"formal source")
    names=[f"event-{m}-{k}" for m,k in proof.TASKS]+["port-0","port-7","port-1"]
    for row,n in zip(doc["checks"],names,strict=True):
        need(row["name"]==n,n);s=text(base/(n+".txt"))
        if n.startswith("port"):
            target="model found: FAIL!" if n=="port-1" else "no model found: SUCCESS!"
            need(target==row["result"] and target in s,n)
        elif n.endswith("-0"):need(row["frame"] is None and "Property proved" in s and "Status = 1" in s,n)
        else:need(f"asserted in frame {row['frame']}" in s and "Status = 0" in s,n)
def review_maps(root,simulations,items):
    doc=get(root/"gates/cost.json")
    verify_proofs(root/"proofs",doc["abc"])
    costs={};v=sim.vectors(items)
    for name in price.SET:
        extra={"mounted.sv":price.top(name)}
        if name!="base":extra.update({"test.sv":price.trial(),"events.txt":v})
        need(doc["inputs"][name]==signature(settle_root.assemble if name=="base" else assemble,extra),"price source")
        rows=[r for r in doc["rows"] if r["variant"]==name]
        need([r["reverse"] for r in rows]==[False,True],name)
        costs[name]=[]
        for row in rows:
            need(row["ports"]["lamp"]==["clk","clk"],"output")
            need(all(row["ports"]["helper"][k]==["draft"] for k in ("draft_a","draft_b","helper")),"draft")
            if name!="base":
                need(row["stats"]==simulations[name][0] and row["trace"]==rows[0]["trace"] and
                     row["trace"][0]==price.stream(text(root/"run"/(name+".txt")))[0] and
                     row["trace"][2]==sum(len(s)-1 for _,s,_ in items),"replay pins")
                if name=="panel":
                    need(all(row["reach"][k]==["send"] for k in ("drive_tap","pickup","panel_supply")),"sender isolation")
                    need(row["reach"]["reference_b"]==[],"strap")
            costs[name].append([row["cost"][k] for k in ("ff","cells","area")])
    return costs
def sparse(rows):
    result=[]
    for row in rows:
        if not result or result[-1][1:]!=row[1:]:result.append(row)
    return result
def bursts(root):
    dest=root/"burst";info=get(dest/"summary.json");items=list(burst.cases());out={}
    need(info["inputs"]==signature(assemble,{"test.sv":burst.fixture(),"events.txt":sim.vectors(items)}),"timing source")
    for width in burst.WIDTHS:
        for mode in ("panel","poll"):
            key=f"{mode}-{width}";s=text(dest/(key+".txt"))
            need(info["hashes"][key]==digest(s),key)
            rows=burst.read(s,width,mode,items)
            for k,q in rows.items():
                trace=q.pop("edges")
                need([r[0] for r in trace]==list(range(501,561)),"times")
                q["signals"]=sparse([[t,tx,int(bool(tx) and (t%20==0 or t%20>=21-width)),rx] for t,tx,rx in trace])
                out.setdefault(k+"/"+str(width),{})[mode]=q
    return out
def verify(root=ROOT):
    inputs=list(sim.cases());receipts=get(root/"run/results.json")
    need(receipts["inputs"]==signature(assemble,{"test.sv":sim.fixture(),"events.txt":sim.vectors(inputs)}),"inputs")
    sims={}
    for mode in MODES:
        sims[mode]=sim.parse(text(root/"run"/(mode+".txt")),inputs,mode)
        need(sims[mode][0]==receipts["stats"][mode],mode)
    sim.compare(sims)
    costs=review_maps(root,sims,inputs);pulses=bursts(root)
    events={}
    for i,(meta,seq,keep) in enumerate(inputs):
        key=sim.key(meta);r=sims["panel"][1][key]
        at=meta["at"] if meta["width"] else meta["press"]
        assert r["at"]==meta["press"]
        moment=next(row for t,e,row in seq if t==at)
        view=[moment[t] for t in ("illuminate","drive_tap","pickup","bad_primary","bad_l","bad_r")]
        if keep:
            probe=next(x for x in r["rows"] if x[0]==at)
            need(probe[3:9]==view,(key,"physical projection"))
        runs=[]
        for name in MODES:
            z=sims[name][1][key]
            runs.append([z[k] for k in ("drop","receive","vote","writes","bank","start")])
        events[key]=[i,at,meta["width"],meta["fast"],view,runs]
    need(len(events)==2892 and len(pulses)==130,"data size")
    print("PASS 2,892 x 9 path trials, 260 intermittent trials, four proofs, 10 controls and witnesses, eight gate replays")
    return dict(history=events,bursts=pulses,widths=burst.WIDTHS,cost=costs,stats=receipts["stats"],modes=MODES)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="gap-rebuild-") as tmp:
        d=Path(tmp)
        for script,bucket,limit in [("gap_run","run",240),("gap_burst","burst",120),("gap_proof","proofs",160),("gap_price","gates",406)]:
            extra=[d/"run"] if bucket=="gates" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/bucket,*extra],cwd=HERE,timeout=limit,check=True)
        need(verify(d)==verify(),"data comparison")
        for p in ("run/results.json","burst/summary.json","proofs/proof.json","gates/cost.json"):
            need(get(d/p)==get(ROOT/p),p)
        for n in MODES:
            f="run/"+n+".txt";need((d/f).read_bytes()==(ROOT/f).read_bytes(),n)
        print("PASS fresh pin logs, panel state proofs, sampled return checks, transfer fixtures and mapped gates")
def page():
    base=text(HERE/"wire.in");src=text(HERE/"gap.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("gap_results.py [--all | --write]")
    file=HERE/"Across-the-Gap.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
