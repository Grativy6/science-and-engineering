"""Reconstruct the offline viewer from the sampled hardware and proof reports."""
from light_root import *
from writer_results import TOOLS,get
from edge_results import signature
import light_run as lab,light_price as price,light_delay as delay,light_proof as proof
import click_root
import json,subprocess as sp

def formal_check(base,engine):
    info=get(base/"proofs.json")
    need(info["abc"]==engine,"tool pin")
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);fs=assemble(d)
        want={n:digest(text(d/n)) for n in fs}
        want["cut.sv"]=digest(proof.cut(d))
        need(proof.cut(d)==text(base/"cut.sv"),"port harness")
    for n in ("light_monitor.sv","light_laws.sv"):want[n]=sha(HERE/n)
    need(info["inputs"]==want,"proof version")
    names=[f"{owner}-{i}" for owner,count in [("laws",7),("port",2),("order",5)] for i in range(count)]
    for n,row in zip(names,info["checks"],strict=True):
        need(row["name"]==n,n)
        s=text(base/(n+".txt"))
        if n.startswith("order"):
            if n=="order-0":need(row["frame"] is None and "Property proved" in s and "Status = 1" in s,n)
            else:need(f"asserted in frame {row['frame']}" in s and "Status = 0" in s,n)
        else:
            expected="no model found: SUCCESS!" if n.endswith("-0") else "model found: FAIL!"
            need(expected in s and row["result"]==expected,n)
def projected(x):
    return [x["result"] if x["known"] else -1,x["agreed"],x["writes"],x["bank"],x["lit"],x["start"],x["match"]]
def capture(table,key):
    obs=table["all"][key]
    for mode in table:
        q=table[mode][key]
        need(all(q[k]==obs[k] for k in ("face","at","request","primary","left","right","health","independent")),key)
    same=("id","face","at","request","primary","left","right","health","independent","ready","recorded","duplicate","vote")
    return {**{k:obs[k] for k in same},"results":{name:projected(r[key]) for name,r in table.items()},
            "pins":[[v[j] for j in (0,1,3,4,5,6,7,8,9,10,13,14,16)] for v in obs["rows"] if 460<=v[0]<=900]}
def verify(root=ROOT):
    cases=list(lab.cases());v=lab.vectors(cases)
    refs=get(root/"trials/results.json");prices=get(root/"mapped/cost.json")
    formal_check(root/"proofs",prices["abc"])
    fixture=lab.fixture()
    need(refs["inputs"]==signature(assemble,{"test.sv":fixture,"events.txt":v}),"drive pins")
    full={};grid={}
    for mode in MODES:
        raw=text(root/"trials"/(mode+".txt"))
        stats,full[mode]=lab.check(raw,mode,cases)
        need(stats==refs["stats"][mode],mode)
        for row in raw.splitlines():
            if not row.startswith("end "):continue
            fields=list(map(int,row.split()[1:]));k=fields[0];key=cases[k][0]
            if key[1]!="grid":continue
            z=dict(zip(lab.COLUMNS,fields[1:],strict=True))
            event=grid.setdefault("/".join(map(str,key)),dict(id=k,face=z["face"],request=z["request"],at=z["at"],
               primary=z["primary"],left=z["left"],right=z["right"],health=z["health"],independent=z["independent"],
               ready=z["ready"],recorded=z["recorded"],duplicate=z["duplicate"],vote=z["vote"],results={}))
            event["results"][mode]=projected(z)
    lab.comparisons(full)
    need(len(grid)==1280 and len(full["all"])==44 and all(len(g["results"])==6 for g in grid.values()),"sweep")
    details={key:capture(full,key) for key in full["all"]}
    delays=list(delay.inputs());info=get(root/"delay/record.json")
    need(list(delay.DELAYS)==info["delay"] and info["inputs"]==signature(assemble,
         {"test.sv":fixture,"events.txt":lab.vectors(delays)}),"delay version")
    delayed={}
    for m in ("all","quorum"):
        q=text(root/"delay"/(m+".txt"))
        delayed[m]=delay.parse(q,m,delays)
        need(info["stats"][m]==dict(raw=digest(q),starts=sum(r["lit"] for r in delayed[m].values())),"delay")
    for key in delayed["all"]:details[key]=capture(delayed,key)
    costs={}
    for name in price.SET:
        init={"mounted.sv":price.top(name)}
        if name!="prior":init.update({"events.txt":v,"trial.sv":price.trial()})
        need(prices["inputs"][name]==signature(click_root.assemble if name=="prior" else assemble,init),"netlist pins")
        rows=[z for z in prices["rows"] if z["variant"]==name]
        need([r["reverse"] for r in rows]==[False,True],name)
        costs[name]=[]
        for r in rows:
            need(r["layout"]["lamp"]==["clk","clk"],"lamp gate")
            need(all(r["layout"]["helper"][k]==["draft"] for k in ("draft_a","draft_b","helper")),"draft")
            if name!="prior":
                need(r["stats"]==refs["stats"][name] and r["trace"]==rows[0]["trace"] and
                    r["trace"][0]==price.stream(text(root/"trials"/(name+".txt")))[0] and
                    r["trace"][2]==sum(len(seq)-1 for _,seq,_ in cases),"gate samples")
            costs[name].append([r["cost"][k] for k in ("ff","cells","area")])
    print("PASS",len(cases),"x",len(MODES),"schedules,",len(delays),"x 2 timing paths, three proofs, 11 witnesses, six mappings, four gate replays")
    return dict(stories=details,grid=grid,stats=refs["stats"],cost=costs)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="light-evidence-") as tmp:
        d=Path(tmp)
        for file,part,limit in [("light_run","trials",139),("light_delay","delay",55),("light_proof","proofs",196),("light_price","mapped",265)]:
            extra=[d/"trials"] if part=="mapped" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(file+".py"),d/part,*extra],cwd=HERE,check=True,timeout=limit)
        need(verify(d)==verify(),"extracted viewer data")
        for f in ("trials/results.json","delay/record.json","proofs/proofs.json","mapped/cost.json"):
            need(get(d/f)==get(ROOT/f),f)
        for m in MODES:
            p="trials/"+m+".txt";need((ROOT/p).read_bytes()==(d/p).read_bytes(),m)
        print("PASS rebuilt RTL reports, all final records, gate maps, delays and proof comparisons")
def page():
    base=text(HERE/"wire.in");src=text(HERE/"light.in")
    need(src.count("__DATA__")==1 and src.count("__STYLE__")==1,"template")
    style=base[base.index("<style>"):base.index("</style>")+8]
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("light_results.py [--all | --write]")
    p=HERE/"The-Light-Itself.html";s=page()
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as f:f.write(s)
    need(text(p)==s,"page changed")
    print("PASS",p.name,len(s.encode()),"bytes")
