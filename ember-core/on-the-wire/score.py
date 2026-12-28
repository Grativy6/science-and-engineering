"""Audit actual layout and timing reports. Missing physical checks never count as a win."""
import hashlib,json,re,sys
from pathlib import Path
from read_times import need,parse
HOME=Path(__file__).resolve().parent
import zipfile
REC=zipfile.Path(HOME/"measurements.zip")
FIN=HOME.parent/"photo-finish"
ENDS=HOME.parent/"both-ends"
def get(p):return json.loads(p.read_bytes())
def near(x,y,tol):need(abs(x-y)<tol,(x,y))
def read_layout(b,r,d):
    tag=f"{b}x{r}"
    first=get(FIN/"results.json")[b-32]
    prior,=[s for s in first["cases"] if s["rate"]==r]
    h=get((ENDS if r==8 else FIN)/"runs"/tag/"measurements.json")["netlist"]
    a=get(d/"matched.json");g=get(d/"geometry.json");test=get(d/"replay.json")
    need(a["sha256"]==h["margin.v"]["sha256"] and a["original"]==prior["cells"],"identity")
    p=(d/"place1.log").read_text()
    need(int(re.search(r"LINKED (\d+)",p)[1])==a["expected"]==a["original"]+2,"link")
    ck=(d/"clock2.log").read_text()
    need("MILESTONE cts_done" in ck,"CTS")
    buffers=int(re.search(r"Removed (\d+) buffers",ck)[1])
    need(buffers==int(re.search(r"(\d+) clock buffers",(d/"clock_cones.txt").read_text())[1]),"clock-only tree")
    route=d/("strong.log" if (d/"strong.log").exists() else "global.log")
    log=route.read_text()
    need("MILESTONE done" in log and "VIOLATED" not in log.split("MEASURE final")[-1].split("Startpoint:")[0],"guide electrical checks")
    grt=(d/"global.log").read_text()
    logs=re.findall(r"(?m)^Total\s+\d+\s+\d+\s+[\d.]+%\s+(\d+) /\s*(\d+) /\s*(\d+)",grt)
    need(logs and set(logs[-1])=={"0"},"congestion")
    dr=(d/"dr2.log").read_text()
    drc=[int(v) for v in re.findall(r"Number of violations = (\d+)",dr)]
    need("[ERROR" not in dr and "Complete detail routing" in dr,"routing errors")
    need(drc and "MILESTONE dr_done" in dr and "CONNECTED 1" in dr,"connected")
    via=int(re.findall(r"Total number of vias = (\d+)",dr)[-1])
    length=float(re.findall(r"Total wire length = ([\d.]+) um",dr)[-1])
    # Independent geometric count over every Manhattan segment and via, excluding PDN.
    near(length,g["wire_um"],max(2,length*0.0001))
    need(via==g["via_records"],"via count")
    ex=(d/"extract.log").read_text()
    need("MILESTONE measured" in ex and "CONNECTED 1" in ex and "ERROR " not in ex,"SPEF extraction")
    rc=[int(v) for v in re.search(r"Extract (\d+) nets, (\d+) rsegs, (\d+) caps, (\d+) ccs",ex).groups()]
    need(all(rc),"extraction")
    nominal=parse(ex,b,r)
    need(g["total_cells"]==nominal["cells"]==test["cells"],"cell counts")
    need(g["isolated_outputs"]+g["unconnected_load_outputs"]==g["unannotated"],"unannotated drivers")
    need(test["comb"]+test["ff"]+test["ties"]+test["dummy_loads"]==test["cells"],"logic")
    need(test["ff"]==sum(sum(z) for z in nominal["banks"].values())==prior["flops"],"storage")
    need(test["loads"]==prior["tests"] and test["reply"]==prior["tick"] and test["mismatches"]==0,"samples")
    periods=prior["tick"]-1
    need(periods==prior["periods"]==(prior["private"]+r-1)//r+10,"protocol")
    # Every clock has the proper phase and all period-independent constraints match.
    trials={}
    for key,factor in [("clock",1),("slow",1.005),("fast",.995)]:
        setup=(d/(key+".sdc")).read_text()
        need("set_wire_load_model" not in setup and "set_multicycle_path" not in setup and "set_false_path" not in setup,"no timing exceptions added")
        need("set_clock_uncertainty -setup 0.050" in setup and "set_clock_uncertainty -hold 0.050" in setup,"uncertainty")
        clocks=re.findall(r"create_clock -name (\w+) -period ([\d.]+) -waveform \{([\d.]+) ([\d.]+)\}",setup)
        need(len(clocks)==r//2,"clock count")
        period=nominal["nominal"] if key=="clock" else nominal["need"]*factor
        for j,(c,T,x,y) in enumerate(clocks):
            near(float(T),period,.000001);near(float(x),j*period/r,.000001);near(float(y),(.5+j/r)*period,.000001)
        if key=="clock":continue
        raw=(d/(key+".log")).read_text()
        z=parse(raw,b,r)
        need("MILESTONE replayed" in raw and z["cells"]==nominal["cells"] and z["banks"]==nominal["banks"],"fresh DEF")
        need("Found 0 partially unannotated drivers" in raw and int(re.search(r"Found (\d+) unannotated drivers",raw)[1])==g["unannotated"],"driver coverage")
        need(not z["unconstrained"],"constraint coverage")
        pred=min((period-v["period"])*v["gap"] for v in nominal["pairs"])
        near(z["setup"],pred,.003)
        near(z["min_slack"],nominal["min_slack"],.003)
        need((key=="slow")== (z["setup"]>0),"bracket sign")
        trials[key]=dict(period=period,setup=z["setup"],hold=z["min_slack"],violations=len(z["electrical"]))
    need(not nominal["unconstrained"],"clock and endpoint coverage")
    holds=min([nominal["min_slack"]]+[u["hold"] for u in trials.values()])
    usable=drc[-1]==0 and holds>=0 and not nominal["electrical"] and not any(v["violations"] for v in trials.values())
    print("CHECK",tag,"DRC",drc[-1],"min",holds,"electrical",len(nominal["electrical"]),"usable",usable,flush=True)
    if (d/"drc.rpt").exists() and drc[-1]==0:need(not (d/"drc.rpt").read_text().strip(),"DRC file")
    return dict(tag=tag,bits=b,edges=r,steps=prior["private"],tick=prior["tick"],prior=prior["model"]["us"],periods=periods,
                us=periods*nominal["need"]/1000,clock=nominal["limit"],cellCount=g["total_cells"],ff=test["ff"],before=prior["cells"],
                geometry=g,tests=test["loads"],drc=drc,passes=usable,minSlack=holds,critical=nominal["details"],
                checks=trials,electrical=nominal["electrical"],rc=rc,oldBuffers=buffers,
                fixes=re.findall(r"(?m)^RESIZED (.*)$",log),pairs=len(nominal["pairs"]))
def select(b,r,preview=False):
    tag=f"{b}x{r}"
    first=REC/"layouts"/tag
    fixed=REC/"repaired"/tag
    if not (first/"manifest.json").exists() and preview:return None
    case=read_layout(b,r,first)
    first_check=case
    for sub in ("repaired","revision-2","revision-3"):
        fixed=REC/sub/tag
        if not (fixed/"manifest.json").is_file():continue
        other=read_layout(b,r,fixed)
        initial=get(first/"manifest.json")
        revised=get(fixed/"manifest.json")
        need(initial["inputs"]["dr.odb"]==revised["inputs"]["starting.odb"],"wrong starting layout")
        need(initial["inputs"].get("strong.odb",initial["inputs"]["grt.odb"])==revised["inputs"]["original_guides.odb"],"original guides")
        need(case["steps"]==other["steps"] and case["ff"]==other["ff"],"initial and revised state")
        log=(fixed/"dr2.log").read_text()
        drivers=re.findall(r"(?m)^ECO_DRIVER (.+)$",log)
        need(len(drivers)>0 and not case["passes"],"unnecessary repair")
        other["repair"]=dict(sub=sub,changes=drivers,earlier_errors=first_check["electrical"],earlier_us=first_check["us"],
            previous=case.get("repair"),prior_misses=case["electrical"],
            moved=len(re.findall(r"(?m)^ECO_MOVED ",log)),affected=len(re.findall(r"(?m)^AFFECTED ",log)))
        case=other
    return case

def signatures(b,r,fixed,case):
    step=case.get("repair",{}).get("sub","first")
    if step=="repaired":step="fixed"
    file=REC/"connectivity"/f"{b}x{r}-{step}.json"
    a=get(file)
    src,dst=a["before"],a["after"]
    need(src["instances"]==case["before"]+2 and dst["instances"]==case["cellCount"],"distinct physical runs")
    need(all(src[k]==dst[k] for k in ("registers","inputs","outputs","functional")),"functional pins changed")
    need(dst["registers"]==case["ff"] and dst["outputs"]==b+43,"state or port count")
    return dst

def halfway(runs):
    c4,c8=runs[1:]
    early=min(c["us"] for c in runs)
    nearest=min(c["us"] for c in runs if c["us"]!=early)
    trials=[]
    target=(c4["us"]+c8["us"])/2
    # For the other clocks each reader's own independent ±0.5% checks
    # already discriminate a lead if the two brackets are disjoint.
    for case in (c4,c8):
        d=REC/"deadlines"/case["tag"]
        if not (d/"compare.log").is_file():
            need(abs(c4["us"]-c8["us"])>.005*(c4["us"]+c8["us"]),"overlapping bounds")
            continue
        text=(d/"compare.log").read_text()
        need("MILESTONE replayed" in text,"reloaded layout")
        m=parse(text,case["bits"],case["edges"])
        T=float(re.search(r"-period ([\d.]+)",(d/"compare.sdc").read_text())[1])
        near(T*case["periods"]/1000,target,.000001)
        need(m["cells"]==case["cellCount"] and m["min_slack"]>0 and not m["unconstrained"] and not m["electrical"],"comparison validity")
        need((m["setup"]>0)==(case["us"]<target),"missed common deadline")
        near((T-case["critical"]["period"])*case["critical"]["gap"],m["setup"],.003)
        trials.append(dict(tag=case["tag"],target=target,margin=m["setup"],minimum=m["min_slack"]))
    need(len(trials) in (0,2),"comparison pair")
    need(early*1.005<nearest*.995,"winner check intervals overlap")
    return trials

def calculate():
    rows=[]
    for b in (32,33):
        runs=[select(b,r) for r in (2,4,8)]
        need(len({k["steps"] for k in runs})==1,"unequal work")
        for z in runs:
            z["signature"]=signatures(b,z["edges"],"repair" in z,z)
        order=sorted(runs,key=lambda k:k["us"])
        rows.append(dict(bits=b,cases=runs,order=[v["edges"] for v in order],complete=all(x["passes"] for x in runs),
                         lead=order[1]["us"]-order[0]["us"],common=halfway(runs)))
    return rows
if __name__=="__main__":
    out=calculate()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x") as f:json.dump(out,f,indent=1)
