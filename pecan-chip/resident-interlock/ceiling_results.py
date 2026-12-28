"""Bind the deadline inspector to measured histories, including the retry counterexamples."""
from pathlib import Path
import json,sys,tempfile,subprocess as sp
from ceiling_root import *
from ceiling_run import cases,fixture,judge,compare,vectors,digest
from ceiling_price import installed
from ceiling_proof import model,TASKS
from seven_run import normal
from ink_size import project,gated
from writer_results import TOOLS,get
def check(base=ROOT):
    record=get(base/"series/runs.json");maps=get(base/"gates/size.json");proof=get(base/"proof/audit.json")
    items=list(cases());trials={};sizes={}
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=assemble(d)
        src={n:digest(text(d/n)) for n in files}
    pin=digest(vectors(items))
    need(record["inputs"]==dict(src,**{"commands.txt":pin,"bench.sv":digest(fixture())}),"stimuli")
    need(proof["inputs"]==dict(src,**{"proof.sv":digest(model())}) and model()==text(base/"proof/monitor.sv"),"proof")
    need(maps["inputs"]==src and maps["abc"]==proof["abc"] and maps["drive"]==pin and maps["bench"]==digest(normal(gated())),"pins")
    for r,(s,t,prove) in zip(proof["checks"],TASKS,strict=True):
        name=NAMES[s]+str(t);need(r["name"]==name,name)
        log=text(base/"proof"/(name+".txt"))
        if prove:need(r["frame"] is None and "Status = 1" in log and "Property proved" in log,name)
        else:need(f"asserted in frame {r['frame']}" in log and "Status = 0" in log,name)
    signatures={}
    for i,name in enumerate(NAMES):
        log=text(base/"series"/(name+".txt"))
        trials[name]=judge(log,i,items)
        need(trials[name]["totals"]==record["totals"][name],name)
        signatures[name]=digest(project(log,7))
    compare(trials)
    for r in maps["rows"]:
        v=r["variant"]
        need(digest(installed(NAMES.index(v)))==r["wrapper"] and signatures[v]==r["signature"],v)
        need(r["ff"]==52+5*(v=="elapsed"),v)
        sizes.setdefault(v,[]).append([r["ff"],r["cells"],r["area"]])
    need(len(sizes)==3 and all(len(v)==2 for v in sizes.values()),"mappings")
    table={};example={}
    for j,(label,key,seq,extra,_) in enumerate(items):
        if label=="allocation":
            table[key]=[[a-active if a>=0 else -1,b-active if b>=0 else -1,out] for name in ("compact","renew","unbounded")
             for active,b,raw,a,out in [trials[name]["edges"][j]]]
        if label=="story" and key.split("/")[1] in ("plain","limit","over","retry","renew","hung","stops","fixture","last","earliest","wrong","ack_repeat"):
            for name in ("compact","elapsed","one_tick","renew","unbounded"):
                z=trials[name]["stories"][key]
                votes,commands,complete,bank,started,effect,start,prior,at,expiry=z["result"]
                need(at>=0 and len(z["rows"])==len(seq),"story")
                steps=[]
                for n,r in enumerate(z["rows"][at+1:],1):
                    k=seq[at+n][0]
                    steps.append([k,r["storage_stage"],r["step"],r["credit"],r["cost"],r["expiry"],r["program_bit"],r["bank"],r["start"],r["phase"]])
                example[key+"/"+name]=dict(rows=steps,start=start-at if started else -1,
                     expiry=expiry-at if expiry>=0 else -1,bank=bank,effect=effect)
    need(len(table)==1980,"allocations")
    for k,recorded in table.items():
        a,b,delays=k.split("/");expense=sum(map(int,delays))
        need(recorded[0][0]==(18+expense if expense<=7 else -1) and recorded[2][0]==18+expense,k)
    # Same suffix separating any two initial amounts of delay while still
    # waiting at the first command. A constant helper can accompany either.
    witness=[]
    for a in range(8):
        for b in range(a+1,8):
            extra=8-b
            need(table[f"1/0/{a+extra}000"][0][0]>=0 and table["1/0/8000"][0][0]<0,"prefix")
            witness.append([a,b,extra])
    print("PASS",len(items),"histories on 5 designs,",len(witness),"separated delays, 2 PDR checks, 6 witnesses, 6 mapped simulations")
    return dict(prices=sizes,stories=example,table=table,lower=witness)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="spare-rebuild-") as td:
        d=Path(td)
        for cmd,name,limit in (("ceiling_run","series",158),("ceiling_proof","proof",215),("ceiling_price","gates",248)):
            extra=[d/"series"] if cmd=="ceiling_price" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(cmd+".py"),d/name,*extra],cwd=HERE,check=True,timeout=limit)
        need(check(d)==check(),"page output")
        for p in ("series/runs.json","proof/audit.json","gates/size.json"):
            need(get(ROOT/p)==get(d/p),p)
        print("PASS fresh clocked runs, AIGs and timing controls")
def page():
    src=text(HERE/"ceiling.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("ceiling_results.py [--all | --write]")
    html=page();p=HERE/"Seven-to-Spare.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"page drift")
    print("PASS",p.name,len(html.encode()),"bytes")
