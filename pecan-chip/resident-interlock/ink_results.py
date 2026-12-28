"""Verify the actual retention traces, proof records and reader pin projections.
No hardware actions. The offline viewer uses measured cut rows only.
"""
from pathlib import Path
import json,sys,tempfile,subprocess as sp
from ink_root import ROOT,HERE,text,need,sha,assemble
from ink_cases import cases,first,vectors,order,lead,bench
from ink_run import score,digest
import ink_prove,ink_stress,ink_size,ink_boundary,ink_check,ink_codes
import seven_run,seven_root,seven_prove
from writer_results import get,TOOLS
SEVEN=seven_root.ROOT
def normalized(p):return digest(text(p))
def pins(d,files):return {n:normalized(d/n) for n in files}
def check_stats(root,listed,records):
    for row,(name,prove) in zip(records,listed,strict=True):
        s=text(root/(name+".txt"))
        if prove:need("Status = 1" in s and "Property proved" in s and row["frame"] is None,name)
        else:need("Status = 0" in s and f"asserted in frame {row['frame']}" in s,name)
def verify_sources(base,more):
    sim=get(base/"first/runs.json");raw=get(base/"adjacent/result.json")
    proof=get(base/"proof/formal.json");stress=get(base/"strong/stress.json")
    sizes=get(base/"hardware/size.json");upper=get(more/"pdr/proof.json")
    higher=get(more/"trials/runs.json");price=get(more/"price/size.json")
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);files=assemble(d);expected=pins(d,files)
        need(sim["files"]==dict(expected,**{"bench.sv":digest(bench())}),"primary")
        need(raw["files"]==dict(expected,**{"bench.sv":digest(ink_boundary.fixture())}),"consecutive reads")
        need(stress["inputs"]==proof["inputs"]==dict(expected,**{"proof.sv":digest(ink_prove.model())}),"proof image")
        need(text(base/"proof/checked.sv")==ink_prove.model(),"witness file")
        need(sizes["inputs"]==dict(expected,**{"installed.sv":digest(ink_size.wrapper())}) and
             sizes["bench"]==digest(ink_size.gated()),"primary mapping")
        m=d/"extended";m.mkdir()
        big=pins(m,seven_root.assemble(m))
        need(higher["files"]==big and upper["inputs"]==dict(big,**{"audit.sv":digest(seven_prove.model())}),"extended")
        need(text(more/"pdr/audit.sv")==seven_prove.model() and upper["control"]==digest(seven_root.variant(True)),"control")
        need(price["inputs"]==dict(big,**{"installed.sv":digest(ink_size.wrapper())}) and
             price["bench"]==digest(seven_run.normal(ink_size.gated())),"new gate mapping")
    need(len({x["abc"] for x in (proof,stress,sizes,upper,price)})==1 and sizes["library"]==price["library"],"libraries")
    for folder,record,inputs in (("proof",proof,ink_prove.tasks()),("strong",stress,ink_stress.stronger())):
        names=[("-".join(map(str,t[:5])),t[5]) for t in inputs]
        need([x["name"] for x in record["tests"]]==[n for n,_ in names],"test list")
        check_stats(base/folder,names,record["tests"])
    for a,b in zip(upper["checks"],seven_prove.TASKS,strict=True):
        need((a["test"],a["common_first"])==b[:2],"observer mode")
    check_stats(more/"pdr",[(f"case{n}",p) for n,c,p in seven_prove.TASKS],upper["checks"])
    measured={}
    for record,dir_ in ((sizes,base/"first"),(price,more/"trials")):
        for r in record["rows"]:
            key=r["top"]+str(r.get("width",7))
            measured.setdefault(key,[]).append([r["ff"],r["cells"],r["area"]])
            if r["top"]=="installed_ink":
                w=r["width"];log=text(dir_/("normal.txt" if w==7 else f"w{w}f0.txt"))
                need(r["signature"]==digest(ink_size.project(log,w)),key)
                need(all(r["fanout"][x]==["draft"] for x in ("helper","draft_a","draft_b")),key)
                need(not set(r["contacts"]["resets"]).intersection(["reading","cmd_ready","ack","occupied","readable"]),key)
    need(len(measured)==9 and all(len(a)==2 for a in measured.values()),"two orders")
    return sim,raw,higher,measured
def observed(ink):
    codes=ink_codes.audit()
    need(codes==get(ink_codes.ROOT/"codes.json"),"codebook")
    logic=get(ink/"readout.json")
    need(logic["source"]==sha(HERE/"ink_read.sv") and logic["codes"]==sha(ink_codes.ROOT/"codes.json"),"read decoder")
    for f in ("words","ink_read"):
        need(ink_check.judge(text(ink/(f+".txt")))==logic["rows"],f)
    need([int(s.split()[2]) for s in text(ink/"ink_who.txt").splitlines() if s.startswith("sense ")]==
         [x[0] for x in logic["rows"]],"mapped recipient")
    return codes
def check(base=ROOT,more=SEVEN,ink=ink_codes.ROOT/"readback"):
    sim,raw,higher,costs=verify_sources(base,more)
    codes=observed(ink)
    seven=seven_root.bound();need(seven==get(SEVEN/"lower.json"),"lower bound")
    need([int(q.split()[2]) for q in text(more/"trials/observer.txt").splitlines() if q.startswith("read ")]==
         [seven_root.who(q) for q in range(128)],"all readouts")
    cuts={};regular={};examples={};totals={};broken={}
    big=seven_run.all_inputs()
    for w in (2,3,5,7):
        if w!=7:
            for fail in range(4):
                key=f"w{w}f{fail}"
                rec=sim["results"][key];items=list(cases(w,fail));log=text(base/"first"/(key+".txt"))
                groups,details=score(log,w,fail,items)
                need(digest(vectors(items))==rec["inputs"] and rec["counts"]==groups and rec["examples"]==len(details),key)
                if not fail:normal=(items,log,groups,details)
                else:broken[key]={k:v["stats"] for k,v in details.items()}
            z=raw["results"][str(w)]
            need(z["input"]==digest(vectors(list(ink_boundary.fault_cases(w)))) and
                 z["cases"]==ink_boundary.score(text(base/"adjacent"/f"width{w}.txt"),w),"lost pulse")
            broken[f"gap{w}"]={k:v["stats"] for k,v in z["cases"].items()}
        else:
            for key,(items,body) in big.items():
                rec=higher["results"][key];log=text(more/"trials"/(key+".txt"))
                groups,details=score(log,7,0,items,read_tolerance=int(key=="adjacent"))
                need(digest(seven_run.vectors(items))==rec["input"] and rec["bench"]==digest(body)
                    and rec["counts"]==groups and rec["examples"]==len(details),key)
                if key=="normal":normal=(items,log,groups,details)
                else:
                    broken["gap7"]={k:v["stats"] for k,v in details.items()}
                    for k,v in details.items():
                        pub=0
                        for q in v["rows"]:
                            if q["start"]:pub=1 if q["start"]==1 else 2
                            if pub:need(all(seven_root.who(v)==pub for v in seven_root.one(q["bank"],7)),k)
        items,log,groups,details=normal
        totals[str(w)]=groups
        for line in log.splitlines():
            if not line.startswith("result "):continue
            t,votes,strobes,done,raw_end,count,mask,at,later,residue=map(int,line.split()[1:])
            label,key,seq,expect,keep=items[t]
            if label!="cut":continue
            who,delay,j,settle,next_owner=map(int,key.split("/"))
            fired_before=0<=at<j
            fired_after=at>=j
            need(not later>=0 and count==int(fired_before)+int(fired_after),"duplicate")
            cuts[f"{w}/{key}"]=[residue,raw_end,int(fired_before),int(fired_after),votes,at]
        for who in (1,2):
            for delay in (0,2):
                act=first(w,who,delay);offset=len(lead(who))
                good=next(j for j,(k,_) in enumerate(act) if k=="decision")
                for j in range(1,len(act)+1):
                    inflight=act[j-1][0] in ("program","busy")
                    for settle in range(1+int(inflight)):
                        for recipient in (1,2):need(f"{w}/{who}/{delay}/{j}/{settle}/{recipient}" in cuts,"offset")
                regular[f"{w}/{who}/{delay}"]=dict(labels=[k for k,r in act],vote=offset-1,decision=good,path=order(w,who))
            selected={"normal":f"delay/{who}/0",**{n:f"named/{who}/{n}" for n in
                ("veto","pause","wrong","other","held","before cut","after cut","retry","rollback","no ack","previous")}}
            examples[f"{w}/{who}"]={n:details[x]["stats"] for n,x in selected.items()}
    need(len(cuts)==1632 and sum(sum(d["cases"] for d in g.values()) for g in totals.values())==4158,"all sizes")
    print("PASS 1,632 cut/retry histories and 4,158 principal schedules including eight bank rollback controls")
    print("PASS 28 symbolic checks and witnesses, 18 mapped blocks, eight matched gate traces, 128 seven-cell observations")
    return dict(cuts=cuts,regular=regular,examples=examples,broken=broken,totals=totals,prices=costs,
              names=seven["decisions"],codes=[p["attribution"] for p in codes["protocols"]])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="replay-strokes-") as wd:
        d=Path(wd);base=d/"simple";more=d/"seven";base.mkdir();more.mkdir()
        for script,target,extra,limit in (
                ("ink_check",d/"old",[],56),("ink_run",base/"first",[],190),
                ("ink_boundary",base/"adjacent",[],70),("ink_prove",base/"proof",[],388),
                ("ink_stress",base/"strong",[],296),("ink_size",base/"hardware",[base/"first"],204),
                ("seven_run",more/"trials",[],178),("seven_prove",more/"pdr",[],324),
                ("seven_size",more/"price",[more/"trials"],175)):
            print("Building",script,flush=True)
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),target,*extra],
               cwd=HERE,timeout=limit,check=True)
        need(check(base,more,d/"old")==check(),"comparison")
        for orig,fresh,keys in ((ROOT,base,("first/runs.json","adjacent/result.json","proof/formal.json","strong/stress.json","hardware/size.json")),
            (SEVEN,more,("trials/runs.json","pdr/proof.json","price/size.json"))):
            for k in keys:need(get(orig/k)==get(fresh/k),k)
        print("PASS cold run, coded writer, volatile reset, fault controls, gate projections and independent readout")
def page():
    src=text(HERE/"ink.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("ink_results.py [--all | --write]")
    html=page();p=HERE/"Before-the-Blink.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"page drift")
    print("PASS",p.name,len(html.encode()),"bytes")
