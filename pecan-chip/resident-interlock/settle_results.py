"""Check the complete waiting experiment and make a self-contained viewer."""
from settle_root import *
import settle_run as lab,settle_price as price,settle_proof as proof
from edge_results import signature
from writer_results import TOOLS,get
import json,subprocess as sp

def check_proofs(root,abc):
    report=get(root/"proof.json");need(report["abc"]==abc,"proof tools")
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);fs=assemble(d)
        want={n:sha(d/n) for n in fs}
        need(proof.cut(d)==text(root/"cut.sv"),"port monitor")
        want["cut.sv"]=digest(proof.cut(d));want["settle_order.sv"]=sha(HERE/"settle_order.sv")
    need(report["inputs"]==want and report["coverage"]==[list(t) for t in proof.coverage()],"proof pins")
    names=[f"order-{m}-{i}" for m,i in proof.TASKS]+["port-0","port-1"]
    for key,r in zip(names,report["checks"],strict=True):
        need(r["name"]==key,key)
        msg=text(root/(key+".txt"))
        if key.startswith("port"):
            answer="no model found: SUCCESS!" if key=="port-0" else "model found: FAIL!"
            need(r["result"]==answer and answer in msg,key)
        elif key=="order-0-0":
            need(r["frame"] is None and "Property proved" in msg and "Status = 1" in msg,key)
        else:need("Status = 0" in msg and f"asserted in frame {r['frame']}" in msg,key)
def charts(d):
    w=d["person"];kind=d["kind"];t=d["press"]
    if kind=="start":suffix=[d["on"],t-lab.ceil_tick(d["on"]+5)-20]
    elif kind=="sweep":suffix=[d["changed"]]
    elif kind=="window":suffix=[t]
    elif kind=="flash":suffix=[t,d["loss"],lab.GRID_DELAYS.index(tuple(d["lag"])),d["form"]]
    else:suffix=[]
    return "/".join(map(str,[w,kind,*suffix]))
def wave(seq):
    # Exactly the held levels of the test fixture before, between and after
    # ordinary edges. A clock sampling at time t observes the row at t.
    keep=[];old=None
    for t,edge,d in seq:
        if t>640:break
        sample=[d["illuminate"],d["bad_primary"],d["bad_l"],d["bad_r"],int(d["button"]),d.get("invalid",0)]
        if old!=sample:keep.append([t,*sample]);old=sample
    return keep
def verify(root=ROOT):
    cases=list(lab.cases());v=lab.vectors(cases)
    trials=get(root/"inputs/results.json");maps=get(root/"mapped/cost.json")
    need(trials["inputs"]==signature(assemble,{"test.sv":lab.fixture(),"events.txt":v}),"reader fixture")
    stored={};prices={}
    for name in MODES:
        data=text(root/"inputs"/(name+".txt"))
        stored[name]=lab.parse(data,cases,name)
        need(trials["stats"][name]==stored[name][0],name)
    lab.compare(stored);check_proofs(root/"checked",maps["abc"])
    for name in price.SET:
        adds={"mounted.sv":price.top(name)}
        if name!="base":adds.update({"trial.sv":price.trial(),"events.txt":v})
        need(maps["inputs"][name]==signature(light_root.assemble if name=="base" else assemble,adds),"mapping pins")
        rows=[r for r in maps["rows"] if r["variant"]==name]
        need([r["rev"] for r in rows]==[False,True],name)
        prices[name]=[]
        for row in rows:
            if name!="base":
                need(row["trace"]==rows[0]["trace"] and row["trace"][0]==price.stream(text(root/"inputs"/(name+".txt")))[0]
                  and row["trace"][2]==sum(len(seq)-1 for _,seq,_ in cases),"mapped traces")
            need(row["ports"]["lamp"]==["clk","clk"] and all(row["ports"]["helper"][k]==["draft"] for k in ["helper","draft_a","draft_b"]),"separation")
            prices[name].append([row["cost"][k] for k in ("ff","cells","area")])
    grid={}
    for i,(a,seq,keep) in enumerate(cases):
        key=charts(a);need(key not in grid,key)
        r=stored["guard"][2][i]
        # Code checked independently from the transport generator.
        changes=wave(seq)
        signals={row[0]:row[1:] for row in changes}
        state=[0]*6
        for t in range(481,641):
            if t in signals:state=signals[t]
            def true(u):
                if u<a["on"]:return 0
                return [lab.route(3-a["person"]),0,9][a["form"]] if a["changed"]<=u<a["changed"]+a["loss"] else lab.route(a["person"])
            need(state[0]==true(t),"emitted light")
            for k,delay in enumerate(a["lag"]):
                if a["kind"]=="blind" or (a["kind"]=="one_stuck" and k==0):continue
                need(state[k+1]==true(t-delay),("transport",key,t,k))
        if r["votes"] and a["kind"] not in ("blind","slow"):
            need(all(true(t)==lab.route(a["person"]) for t in range(a["press"]-20,a["press"]+1)),"prior light")
        q=dict(i=i,at=a["press"],on=a["on"],end=a["until"],d=a["lag"],wave=changes,
               tr=[r[k] for k in ("face","primary","left","right","stamp","recorded","when_sampled")],runs={})
        for name in MODES:
            rec=stored[name][2][i]
            q["runs"][name]=[rec[k] for k in ("first_ready","pre","invalidated","vote","writes","bank","start","first_agreement")]
        if keep:
            q["trace"]=[[x[k] for k in (0,1,8,10,11,12,14,16,19,21)] for x in stored["guard"][1][key]["trace"]
                        if x[0]>=480 and (x[1] or x[0] in [a["press"],a["until"],r["invalidated"]])]
        grid[key]=q
    need(len(grid)==1766,"case count")
    print("PASS",len(grid),"x",len(MODES),"histories, timing invariant, connected-port condition, 10 witnesses and 8 mapped replays")
    return dict(grid=grid,summary=trials["stats"],cost=prices)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="hold-light-") as td:
        folder=Path(td)
        for n,where,limit in (("settle_run","inputs",186),("settle_proof","checked",219),("settle_price","mapped",355)):
            extra=[folder/"inputs"] if where=="mapped" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(n+".py"),folder/where,*extra],cwd=HERE,timeout=limit,check=True)
        need(verify(folder)==verify(),"viewer histories")
        for f in ("inputs/results.json","checked/proof.json","mapped/cost.json"):
            need(get(folder/f)==get(ROOT/f),f)
        for n in MODES:
            f="inputs/"+n+".txt";need((folder/f).read_bytes()==(ROOT/f).read_bytes(),n)
        print("PASS clean run and gate comparisons including full event logs")
def page():
    source=text(HERE/"settle.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(source.count("__STYLE__")==source.count("__DATA__")==1,"template")
    return source.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("settle_results.py [--all | --write]")
    p=HERE/"Hold-the-Light.html";html=page()
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(html==text(p),"page drift")
    print("PASS",p.name,len(html.encode()),"bytes")
