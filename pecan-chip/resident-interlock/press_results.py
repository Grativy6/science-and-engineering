"""Rebind the approval viewer to both clocks and every relevant sensor history."""
from press_root import *
from writer_results import TOOLS,get
from edge_results import signature
import press_probe as probe,press_proof as proof,press_run as sim,press_price as price
import subprocess as sp,json

def proven(base,engine):
    rec=get(base/"audit.json");need(rec["engine"]==engine,"abc")
    need(text(base/"normal.sv")==proof.stepcheck() and text(base/"monitor.sv")==proof.model(),"fresh proof")
    for m,files in rec["versions"].items():
        eq=m=="step"
        extra={"normal.sv":proof.stepcheck()} if eq else {"monitor.sv":proof.model()}
        need(files==signature(lambda d:assemble(d,"local" if eq else m),extra,eq),m)
    tasks={k:(m,t,g) for k,m,t,g in proof.TASKS}
    tasks["step"]=("local",-1,True)
    need({r["name"] for r in rec["checks"]}==set(tasks),"checks")
    for r in rec["checks"]:
        k=r["name"];m,t,induct=tasks[k]
        s=text(base/(k+".txt"));need("Status = "+str(int(induct)) in s and t==r["test"],k)
        if induct:need("Property proved" in s and r["frame"] is None,k)
        else:need("asserted in frame "+str(r["frame"]) in s,k)

def check(base=ROOT):
    first=get(base/"original/old.json")
    need(first["records"]==probe.observe(text(base/"original/old.txt")) and first["inputs"]==
        signature(edge_root.assemble,{"test.sv":probe.bench(),"commands.txt":probe.vectors(list(probe.items()))}),"original")
    rr=get(base/"panels/result.json");cost=get(base/"mapped/result.json")
    data={};prices={}
    items=list(sim.cases());v=sim.vectors(items)
    for mode in MODES:
        path=base/"panels"/(mode+".txt");log=text(path)
        scores,data[mode]=sim.read(log,items,mode)
        need(scores==rr["totals"][mode],mode)
        need(rr["versions"][mode]==signature(lambda d:assemble(d,mode),{"fixture.sv":probe.bench(),"commands.txt":v}),mode)
        if mode in price.COMPARE:
            need(cost["files"][mode]==signature(lambda d:assemble(d,mode),
                 {"test.sv":price.trial(),"commands.txt":v,"visible.sv":price.top()}),"mapped version")
            rows=[q for q in cost["rows"] if q["mode"]==mode]
            need([q["rev"] for q in rows]==[False,True] and rows[0]["samples"]==rows[1]["samples"],"bus")
            prices[mode]=[]
            for r in rows:
                need(r["samples"]["rows"]==sum(len(s)-1 for _,_,s,_ in items),"samples")
                need(r["projection"]==digest(json.dumps(price.project(log))),"pins")
                need(all(v["direct"] and v["flops"]==1 for v in r["report"]["lamps"]),"lamp")
                need(all(r["reach"][k]==["draft"] for k in ("helper","draft_a","draft_b")),"helper")
                prices[mode].append([r["counts"][k] for k in ("ff","cells","area")])
    sim.compare(data);proven(base/"formal",cost["engine"])
    scenes={}
    for k,base_row in data["local"].items():
        group,who,point,count,name,j=k.split("/")
        if not base_row["pins"] or group=="long":continue
        if group=="pause" and point not in ("26","44"):continue
        if group=="pause" and name not in ("wrong_held","late","held","invalid_held","wrong","draft","selected","dark_held","sample","observer"):continue
        if group=="review" and name!="late":continue
        if group=="gap" and name not in ("wrong_held","dark_held"):continue
        cases=[]
        for mode in ("local","old","reject_pause"):
            r=data[mode][k];rows=[]
            for j,(x,y) in enumerate(zip(r["panel"],r["pins"],strict=True)):
                if j<23:continue
                # panel fields are pre-edge, retained bank and lamp are post-edge
                phase,show,seen,down,ok,ref,ce,vote,age,draft=x
                rows.append([j,y[0],phase,show,seen,down,ok,ref,vote,age,y[4],y[6],draft])
            cases.append([r["press"],r["start"],r["bank"],rows])
        scenes[k]=dict(id=base_row["id"],variants=cases)
    print("PASS",len(items),"per mode,",len(MODES),"designs, 28 initial cases,",len(scenes),"scenes, 6 gate mappings")
    return dict(scenes=scenes,prices=prices)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="review-rebuild-") as tmp:
        d=Path(tmp)
        for prog,name,limit in (("press_probe","original",68),("press_run","panels",185),("press_proof","formal",640),("press_price","mapped",340)):
            extra=[d/"panels"] if name=="mapped" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(prog+".py"),d/name,*extra],
                cwd=HERE,check=True,timeout=limit)
        need(check(d)==check(),"record")
        for f in ("original/old.json","panels/result.json","formal/audit.json","mapped/result.json"):
            need(get(d/f)==get(ROOT/f),f)
        for f in ["original/old.txt"]+["panels/"+n+".txt" for n in MODES]:
            need((d/f).read_bytes()==(ROOT/f).read_bytes(),f)
        print("PASS clean history, proof and mapping comparisons")
def page():
    source=text(HERE/"press.in");s=text(HERE/"wire.in")
    css=s[s.index("<style>"):s.index("</style>")+8]
    need(source.count("__DATA__")==1 and source.count("__STYLE__")==1,"template")
    return source.replace("__STYLE__",css).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("press_results.py [--all | --write]")
    html=page();p=HERE/"When-You-Press.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"page drift")
    print("PASS",p.name,len(html.encode()),"bytes")
