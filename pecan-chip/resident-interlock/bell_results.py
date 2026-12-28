"""Verify candidacy, raw history, signed decisions, gate traces and physical cuts."""
from pathlib import Path
import json,sys,tempfile,subprocess as sp
from bell_root import HERE,ROOT,NAMES,assemble,text,need,sha
from bell_cases import programs,vectors,bench
from bell_run import score,verify
from bell_price import projection,gatebench,external
from bell_check import TASKS
import bell_identity
from writer_results import TOOLS,get,digest
def check(base=ROOT):
    sim=get(base/"sample/runs.json");proof=get(base/"proof/proof.json")
    maps=get(base/"mapped/size.json");images=get(base/"image/compare.json")
    items=list(programs());small=list(programs(False))
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=assemble(d)
        pins={f:digest(text(d/f)) for f in files}
        expected=dict(pins,**{"test.sv":digest(bench()),"large.dat":digest(vectors(items)),"small.dat":digest(vectors(small))})
        need(expected==sim["inputs"],"test files")
        need(dict(pins,**{"proof.sv":sha(HERE/"bell_proof.sv")})==proof["inputs"],"proof circuit")
        need(dict(pins,**{"external.sv":digest(external())})==maps["inputs"] and maps["bench"]==digest(gatebench()),"mapping")
        pins.pop("port/hold_interlock.sv")
        for k in ("exact","raw","fixed"):pins[k+".sv"]=digest(bell_identity.controller(d,k))
        pins.update({"truth.sv":sha(HERE/"bell_truth.sv"),"drive.txt":digest(bell_identity.matrix()),"fixture.sv":digest(bell_identity.fixture())})
        need(pins==images["inputs"],"test image")
    calc=bell_identity.patterns(text(base/"image/truth.txt"))
    need(json.loads(json.dumps(calc))==images["truth"],"score check")
    for n in ("exact","raw","fixed"):
        need(bell_identity.check(text(base/"image"/(n+".txt")),n,calc["aliases"])==images["results"][n],n)
    need(maps["abc"]==proof["abc"],"tool")
    for item,(m,t,g) in zip(proof["checks"],TASKS,strict=True):
        name=NAMES[m]+str(t);log=text(base/"proof"/(name+".txt"))
        need(name==item["name"],name)
        if g:need("Status = 1" in log and "Property proved" in log and item["frame"] is None,name)
        else:need("Status = 0" in log and f"asserted in frame {item['frame']}" in log,name)
    trials={};pins_by_name={};grid={};costs={};seen=set();mapped=0
    for i,n in enumerate(NAMES):
        large=i<=2;log=text(base/"sample"/(n+".txt"))
        z=score(log,n,items if large else small);trials[n]=z
        need(z["counts"]==sim["counts"][n],n)
        if i<3:
            pins_by_name[n]=digest(projection(log))
            if n!="valid":
                lookup={}
                for line in log.splitlines():
                    if not line.startswith("end "):continue
                    idx,launch,wants,cue,card,vote,spent,act,word=map(int,line.split()[1:])
                    k,w,rows,_,_,_=items[idx]
                    if k=="matrix":
                        bits=sum(row["contact"]<<j for j,row in enumerate([a for lab,a in rows if lab=="sense"]))
                        _,r=next((lab,r) for lab,r in rows if lab=="call")
                        id_=(w-1)*4096+bits*64+r["u"]*8+r["v"]
                        need(id_ not in lookup and launch==1 and vote==spent==bool(act) and cue==vote,"table")
                        lookup[id_]=wants+2*int(bool(act))
                need(len(lookup)==8192,"input space")
                grid[n]="".join(str(lookup[i]) for i in range(8192))
    verify(trials)
    for row in maps["rows"]:
        n=row["top"];m=row["mode"];rev=row["rev"]
        need((n,m,rev) not in seen,"duplicate build");seen.add((n,m,rev))
        costs.setdefault(n+str(m),[]).append([row["ff"],row["cells"],row["area"]])
        if n in ("local_bell","installed_bell") and m in (0,1,2):
            need(row["paths"]["helper"]==["draft"] and not row["paths"]["relay"],"fanout")
            need(min(row["sample_stages"].values())>=2 and "contact" not in row["resets"],"contact cut")
            if n=="local_bell":need(row["sample_stages"]["notice"]==2,"stages")
        if "transcript" in row:
            need(row["transcript"]==pins_by_name[NAMES[m]],"replay");mapped+=1
    need(mapped==4 and len(seen)==22,"gate counts")
    print("PASS 8,192 combinations + 74 histories per main circuit, two sampled proofs and seven witnesses")
    print("PASS 16,384 score decisions, 1,536 controller loads, 22 mappings, four mapped replays")
    return dict(grid=grid,score=calc,load=images["results"],costs=costs,counts=sim["counts"])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="bell-replay-") as tmp:
        base=Path(tmp)
        for script,place,seconds in (("bell_run","sample",180),("bell_check","proof",226),("bell_price","mapped",260),("bell_identity","image",65)):
            args=[base/"sample"] if script=="bell_price" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),base/place,*args],
                cwd=HERE,timeout=seconds,check=True)
        need(check()==check(base),"data")
        for path in ("sample/runs.json","proof/proof.json","mapped/size.json","image/compare.json"):
            need(get(base/path)==get(ROOT/path),path)
        print("PASS fresh build, responses, state and authority comparisons, truth tables and maps")
def page():
    src=text(HERE/"bell.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("bell_results.py [--all | --write]")
    html=page();f=HERE/"Already-Ringing.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
