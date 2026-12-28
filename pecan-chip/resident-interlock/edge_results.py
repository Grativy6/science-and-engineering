"""Check the failed independent mask and the registered replacement from their own histories."""
from edge_root import HERE,ROOT,MODES,need,text,assemble
from writer_results import get,TOOLS
from post_run import digest
import lamp_root as dual,lamp_events as events,lamp_run as masks
import frozen_probe as hold,ceiling_root as base
import edge_run as sim,edge_proof as proof,edge_price as gate
import json,tempfile,sys,subprocess as sp
from pathlib import Path

def signature(fn,additions,legacy=False):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        names=fn(d)
        if legacy:names+=proof.old_copy(d)
        result={n:digest(text(d/n)) for n in names}
    return result|{n:digest(s) for n,s in additions.items()}

def earlier(first):
    frozen=get(first/"measured/samples.json")
    need(frozen["inputs"]==signature(base.assemble,{"observer.sv":hold.insert(),"commands.txt":hold.inputs()}),"freeze pins")
    need(frozen["records"]==hold.parse(text(first/"measured/pins.txt")),"frozen")
    data=events.inputs();record=get(first/"trials/record.json")
    need(record["files"]==signature(dual.assemble,{"test.sv":events.fixture(),"commands.txt":events.vectors(data)}),"mask pins")
    variants={}
    for name,config in dual.MODES.items():
        raw=text(first/"trials"/(name+".txt"))
        variants[name]=r=masks.parse(raw,config,data)
        need(masks.summarize(r,data)==record["totals"][name],name)
    glitch=[]
    for i,row in enumerate(variants["gate"]):
        if row["transitions"]!=row["start"]:
            j=row["trip"];what=data[i]
            need(row["start"]==0 and row["transitions"]==row["falls"]==1 and j>0 and what[2][j]["edges"]==3,("tie",i))
            glitch.append([i,*what[1][:4],j])
    need(len(glitch)==40 and glitch[0][0]==103,"collision")
    for n in ("gate","parallel"):
        need(gate.project(text(first/"trials"/(n+".txt")))==gate.project(text(first/"trials/gate.txt")),"shadow")
    for who in (1,2):
        for i,(group,m,_,_) in enumerate(data):
            if m[0]!=who:continue
            if group=="pause" and m[4]==45 and m[6]=="none":
                need(variants["gate"][i]["on"]==4 and variants["edge"][i]["on"]==17,"stretch")
            if group=="pause" and m[4]==45 and m[6]=="ref":
                need(variants["reset"][i]["start"]==2 and variants["gate"][i]["start"]==1,"restart")
            if group=="slow" and m[4]==44:
                need(variants["pulse"][i]["start"]==1 and not variants["gate"][i]["start"],"pulse")
    return glitch

def symbolic(path,abc):
    a=get(path/"audit.json")
    extra={"monitor.sv":proof.model(),"equivalence.sv":proof.compare()}
    need(all(text(path/k)==s for k,s in extra.items()),"monitors")
    need(a["abc"]==abc and a["inputs"]==signature(assemble,extra,True),"proof pins")
    for r,(k,t,prove) in zip(a["checks"],[*proof.TASKS,(-1,0,True)],strict=True):
        name="step" if k<0 else f"k{k}-t{t}"
        s=text(path/(name+".txt"))
        need(r["name"]==name and "Status = "+str(int(prove)) in s,name)
        if prove:need(r["frame"] is None and "Property proved" in s,name)
        else:need(f"asserted in frame {r['frame']}" in s,name)

def costs(dest,first,glitch):
    data=get(dest/"mapped/cost.json");prices={}
    symbolic(dest/"proof",data["abc"])
    for name,fn in [("base",base.assemble),("dual",dual.assemble),("island",assemble)]:
        need(data["versions"][name]==signature(fn,{"visible.sv":gate.mounted(name)}),name)
        rr=[r for r in data["rows"] if r["which"]==name]
        need([r["rev"] for r in rr]==[False,True],"orders")
        prices[name]=[]
        for r in rr:
            count=r["count"];b=r["report"];links=r["links"]
            need(count["ff"]==(52 if name=="base" else 59),name)
            prices[name].append([count["ff"],count["cells"],count["area"]])
            need(all(links[n]==["draft"] for n in ("helper","draft_a","draft_b")) and
                 not any(links[n] for n in ("suggestion","relay","back")),"draft")
            if name=="base":continue
            need(links["ref_ok"]==["effects"],"veto")
            island=name=="island";rpt=r["test"]
            if island:
                need(not b["crossings"] and "reader_step" not in b["clear_paths"] and
                  all(v["direct"] and v["flops"]==1 and v["clock"]==["clk"] and not v["external"] for v in b["lamps"]),"lamp register")
            else:need(links["ref_clk"]==["effects"] and len(b["crossings"])==2,"crossing")
            a,p=gate.project(text(dest/"events/island.txt" if island else first/"trials/gate.txt"))
            need(rpt["visible"]==digest(json.dumps(a)) and rpt["pins"]==len(a) and rpt["attempts"]==len(p),"observations")
            need(rpt["rtl_transition_match"] and rpt["transitions"]==digest(json.dumps(p)),"transitions")
            lines=text(dest/"mapped"/(name+"-"+str(int(r["rev"]))+"-edges.txt")).splitlines()
            need(len(lines)==rpt["glitches"] and [int(s.split()[0]) for s in lines]==([] if island else [x[0] for x in glitch]),"pulse set")
    return prices

def check(dest=ROOT,first=dual.ROOT):
    glitch=earlier(first)
    prices=costs(dest,first,glitch)
    data=sim.schedules();record=get(dest/"events/record.json")
    need(record["files"]==signature(assemble,{"test.sv":sim.fixture(),"commands.txt":events.vectors(data)}),"island pins")
    trials={}
    for i,n in enumerate(MODES):
        trials[n],s=sim.judge(text(dest/"events"/(n+".txt")),i,data)
        need(s==record["totals"][n],n)
    sim.controls(trials,data)
    stories={}
    for i,(group,m,seq,_) in enumerate(data):
        if group!="story":continue
        w,_,point,gap,case,press,act=m
        z=trials["island"][i]
        if (point,case) not in ((44,"short"),(44,"miss"),(44,"hold"),(44,"owner"),(44,"ref"),(44,"other"),
            (45,"hold"),(45,"both"),(45,"both_owner"),(45,"both_deny"),(44,"both"),(44,"sample"),(44,"report")):continue
        need(press==z["press"],"story")
        key=f"{w}/{point}/{case}";out=[]
        for j,x in enumerate(z["pins"][press:],press):
            u=seq[j]
            stop=not u.get("owner_live",1) or u.get("deny",0)&w or not u["ref_ok"]
            out.append([x[0],x[2],x[4],int(bool(x[5])),int(bool(x[6])),x[9],int(bool(stop)),
                       *[int(bool(trials[n][i]["pins"][j][6])) for n in MODES[1:]]])
        stories[key]={"id":i,"pulse":[[trials[n][i]["transitions"],trials[n][i]["on"]] for n in MODES],"rows":out}
    need(len(stories)==26,"cards")
    print("PASS 18 held-clock histories, 1724 x 7 mask tests, 3008 x 5 outlet tests, 2 PDR results, 7 witnesses and 6 mappings")
    return dict(glitches=glitch,prices=prices,stories=stories)

def rebuild():
    with tempfile.TemporaryDirectory(prefix="outlet-rebuild-") as tmp:
        d=Path(tmp)
        for cmd,name,limit in (("frozen_probe","measured",50),("lamp_run","trials",210),("edge_run","events",230),
                                ("edge_proof","proof",245),("edge_price","mapped",260)):
            extra=[d/"events",d/"trials"] if name=="mapped" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(cmd+".py"),d/name,*extra],cwd=HERE,check=True,timeout=limit)
        need(check(d,d)==check(),"stories changed")
        for root,p in ((dual.ROOT,"measured/samples.json"),(dual.ROOT,"trials/record.json"),(ROOT,"events/record.json"),
                       (ROOT,"proof/audit.json"),(ROOT,"mapped/cost.json")):
            need(get(root/p)==get(d/p),p)
        for name in ("trials","events"):
            for p in (d/name).glob("*.txt"):
                need(text(p)==text((dual.ROOT if name=="trials" else ROOT)/name/p.name),p.name)
        print("PASS fresh runs, edge logs, AIGs, mappings and original controls")
def page():
    src=text(HERE/"edge.in");base_style=text(HERE/"wire.in")
    block=base_style[base_style.index("<style>"):base_style.index("</style>")+8]
    need(src.count("__DATA__")==1 and src.count("__STYLE__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("edge_results.py [--all | --write]")
    html=page();p=HERE/"One-Last-Edge.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"page drift")
    print("PASS",p.name,len(html.encode()),"bytes")
