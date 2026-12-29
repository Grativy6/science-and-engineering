"""Rebuild the receipt bench from measured light, sensor, transfer and reply records."""
import json,subprocess as sp
from gleam_root import *
from writer_results import get,TOOLS
from edge_results import signature
import gleam_run as sim,gleam_price as price,gleam_proof as proof
def proofs(base,abc):
    p=get(base/"proof.json")
    need(p["abc"]==abc and p["inputs"]=={k:sha(HERE/k) for k in ("gleam_receipt.sv","gleam_monitor.sv")},"formal")
    names=[f"{f}-{t}" for f,n in proof.TESTS for t in range(n+1)]
    for n,r in zip(names,p["checks"],strict=True):
        log=text(base/(n+".txt"));need(r["name"]==n,n)
        if n.endswith("-0"):need("Property proved" in log and "Status = 1" in log and r["frame"] is None,n)
        else:need("Status = 0" in log and f'asserted in frame {r["frame"]}' in log,n)
def verify(root=ROOT):
    items=list(sim.cases());events=sim.vectors(items)
    raw=text(root/"trials/output.txt")
    doc=get(root/"trials/summary.json")
    need(doc["inputs"]==signature(assemble,{"events.txt":events,"test.sv":sim.fixture()}) and
         doc["trace"]==digest(raw),"circuit and events")
    stats,records=sim.parse(raw,items)
    need(stats==doc["stats"] and len(items)==1788,"cases")
    maps=get(root/"mapped/cost.json")
    need(maps["inputs"]["output"]==signature(assemble,{"events.txt":events,"txrx.sv":price.top(),
         "bench.sv":price.bench()}),"netlist inputs")
    proofs(root/"formal",maps["abc"])
    need([v["reverse"] for v in maps["rows"]]==[False,True],"orders")
    clocks=dict(clk=92,button=27,tx_beat=2,rx_beat=7,driver0=1,driver1=1,eye0=2,eye1=2)
    clocks.update({"inverted eye0":1,"inverted eye1":1})
    for v in maps["rows"]:
        need(v["structure"]["clocks"]==clocks and v["price"]["ff"]==sum(clocks.values()),"cell clocks")
        need(v["counts"]==stats and v["trace"]==maps["rows"][0]["trace"] and
             v["trace"][0]==price.stream(raw)[0] and v["trace"][2]==500644,"stream")
        for pin in ("eye","incoming","payload","returned_ack","reply_flip","observer_ok"):
            need(set(v["structure"]["links"][pin])<=set("word ready_mail got mail_error confirmed record flip".split()),pin)
    runs={};archive=[]
    for m,_ in items:
        k=m["key"];z=records[k];mail=z["mail"]
        if k.startswith("prior/") and m["w"]==1:archive.append(k.split("/",2)[2])
        # Compress consecutive identical return observations, preserving time.
        history=[]
        for q in mail:
            if not history or q[1:]!=history[-1][1:]:history.append(q)
        runs[k]=dict(id=z["id"],who=m["w"],asked=z["asked"],grant=z["bank"],writes=z["writes"],
                     sample=z["lit"],drive=z["edges"],face=z["face"],eye=z["saw"],log=history)
    need(len(archive)==758,"prior card cases")
    print("PASS 1,788 runs including 1,516 original histories, 204 filter trials, 3 proofs, 9 witnesses, 2 mapped replays")
    return dict(runs=runs,archive=archive,stats=stats,widths=sim.WIDTHS,filters=sim.LIMITS,costs=[x["price"] for x in maps["rows"]])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="gleam-recheck-") as tmp:
        d=Path(tmp)
        for script,folder,limit in [("gleam_run","trials",190),("gleam_proof","formal",161),("gleam_price","mapped",335)]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/folder,
                    *([d/"trials"] if folder=="mapped" else [])],cwd=HERE,check=True,timeout=limit)
        need(verify(d)==verify(),"data")
        for p in ("trials/summary.json","formal/proof.json","mapped/cost.json"):
            need(get(d/p)==get(ROOT/p),p)
        need((d/"trials/output.txt").read_bytes()==(ROOT/"trials/output.txt").read_bytes(),"raw output")
        print("PASS fresh compilation, raw transitions, proofs, named replies, mapped streams")
def page():
    base=text(HERE/"wire.in");src=text(HERE/"gleam.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("gleam_results.py [--all | --write]")
    file=HERE/"The-Lamp-Writes-Back.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
