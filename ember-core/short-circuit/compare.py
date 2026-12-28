"""Recompute all two-edge comparisons from recorded reports, with no CAD tools."""
from pathlib import Path
import sys,json,re,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
from audit import read,check,near,path_budget,Q
BASE=HERE.parent/"against-the-clock"
REC=HERE
LABELS=("base","bench","narrow","quick","scaled","ranked")
NAMES=("Original","Reciprocal","Range bounds","Reply logic","Single width","Rank offsets")

def confirm(folder,mode):
    if isinstance(folder,dict):
        r=folder[mode]
        s="\n".join(r["report"])
        t="\n".join(r["tcl"])
    else:
        r=read(folder/"measurements.json")[mode]
        s=(folder/(mode+".rpt")).read_text()
        t=(folder/(mode+".tcl")).read_text()
    check("STA_OK" in s and not re.search("^Error",s,re.M),"STA")
    check(t.count("create_clock -name")==1 and "set_false_path" not in t and "set_multicycle_path" not in t,"clocks")
    check(("5K_hvratio_1_1" in t)==(mode!="margin_pins"),"load")
    for side in ("hold","setup"):
        check(("set_clock_uncertainty -"+side+" 0.050" in t)==(mode not in ("raw","sweep")),"uncertainty")
    for kind in ("max","min"):
        block=s.split("TOTAL "+kind+"\n")[1].split("TOTAL")[0]
        slacks=[float(l.split()[-1]) for l in block.splitlines() if re.search(r"\d+\.\d+\s*$",l)]
        near(min(slacks),r[kind]["slack"],1e-6)
    if "paths" in r:
        for path in r["paths"]:
            token="PAIR "+' '.join(x[0]+" "+x[1:] for x in [path["launch"],path["capture"]])+"\n"
            group=s.split(token)[1].split("PAIR")[0].split("TOTAL")[0]
            lines=[l for l in group.splitlines() if l.startswith(path["start"]+" ") and path["end"] in l]
            near(min(float(l.split()[-1]) for l in lines),path["slack"],1e-6)
    return r

def row(label,b,ref):
    d=BASE if label=="base" else REC/"reports"/label
    f=d/"runs"/f"{b}x2" if label=="base" else read(d/f"{b}.json")
    data=read(f/"measurements.json") if label=="base" else f
    net,logic,tree,pad,last=[data[name] for name in ("netlist","logic","tree","pad","margin_change")]
    for key,sha in zip(("direct","tuned","buffered","margin"),(tree["before"],tree["after"],pad["hash"],last["sha"])):
        check(sha==net[key+".v"]["sha256"],"lineage "+key)
    check(logic["ff"]==net["flops"] and logic["ff"]+logic["comb"]==net["cells"],"coverage")
    check(logic["loads"]==ref["answers"] and not logic["mismatches"] and logic["ready"]==ref["ready"] and logic["reply"]==ref["reply"],"gate playback")
    raw,sweep,guard,m,pins=[confirm(f,n) for n in ("raw","sweep","guard","margin","margin_pins")]
    check(raw["min"]["slack"]<0 and raw["slew_fails"]>0,"negative control")
    check(sweep["min"]["slack"]<0 and not sweep["slew_fails"],"fanout control")
    # Some candidates meet the new guard earlier. Record the actual sign.
    check(guard["max"]["slack"]>0 and not guard["slew_fails"],"intermediate")
    check(m["warnings"]==1 and len(net["constant_endpoints"])==2,"constant endpoints")
    check(sum(m["banks"]["I"])==logic["ff"],"banks")
    elapsed=ref["reply"]-1
    def timing(r):
        w=path_budget(r,2)
        p=r["required"]
        return dict(ns=p,mhz=1000/p,us=elapsed*p/1000,segment=w["delay"],pair=w["launch"]+" · "+w["capture"],
                    slack=r["min"]["slack"],edges=[x["delay"] for x in r["paths"]])
    model=timing(m)
    w=path_budget(m,2)
    def endpoint(k):return net["endpoints"][w[k].split("/")[0]].replace(chr(92),"")
    trials=[]
    for case,factor in (("bracket_fast",.99),("bracket_slow",1.01)):
        z=confirm(f,case)
        near(z["period"],m["required"]*factor,1.e-6)
        near(z["max"]["slack"],min(z["period"]*p["fraction"]-p["delay"] for p in m["paths"]))
        check((z["max"]["slack"]>0)==(factor>1) and z["min"]["slack"]>0 and z["slew_fails"]==0,case)
        trials.append(z["max"]["slack"])
    rates=[]
    if label in ("scaled","ranked"):
        extra={("ranked",32):(23.8,23.9),("scaled",33):(23.8,24.2,24.3)}
        for mhz in (23,24,25)+extra.get((label,b),()):
            z=confirm(f,"mhz"+str(mhz))
            near(z["period"],1000/mhz,1.e-6)
            path_budget(z,2)
            near(z["max"]["slack"],min(z["period"]*p["fraction"]-p["delay"] for p in m["paths"]))
            check((z["max"]["slack"]>=0)==(model["mhz"]>=mhz),"round rate")
            rates.append(dict(mhz=mhz,setup=z["max"]["slack"],minimum=z["min"]["slack"],us=elapsed/mhz))
    return dict(version=label,label=NAMES[LABELS.index(label)],bits=b,model=model,pins=timing(pins),rates=rates,
                cells=net["cells"],flops=net["flops"],start=endpoint("start"),end=endpoint("end"),trials=trials,
                guard=guard["min"]["slack"],reply=ref["reply"],steps=ref["private_steps"],loads=logic["loads"])

def calculate():
    src=read(REC/"survey.json")
    check(len(src["exports"])==10 and min(src[k]["tests"] for k in ("constants","common"))>0,"divider tests")
    stored=read(REC/"replays.json")
    prior_checks=read(Q/"results.json")
    ranks=stored["ranks"]
    check([r["checked"] for r in ranks]==[49152,49152] and [r["selected"] for r in ranks]==[1530,1980],"rank offsets")
    totals=stored["bounds"]
    check(totals["bill"]==511*1030 and totals["single_width"]==sum(range(512)),"bounds")
    for test in ("order","bench","witness","cut","damage","control"):
        ref=prior_checks[test]
        for v in ("","scaled_","ranked_"):
            check(stored[v+test]==(ref if test=="control" else ref[::2]),(v,test))
    outputs=[]
    for case,prior in zip(prior_checks["bench"][::2],read(BASE/"results.json")[::2],strict=True):
        b=case["bits"]
        rows=[row(l,b,case) for l in LABELS]
        first=rows[0]
        for key in ("mhz","ns","us"):near(first["model"][key],prior["model"][key],1.e-8)
        for v in rows:
            check(v["flops"]==first["flops"],"state changed")
            v["speed"]=v["model"]["mhz"]/first["model"]["mhz"]
            v["saved"]=1-1/v["speed"]
            v["fewer"]=1-v["cells"]/first["cells"]
        best=max(rows,key=lambda v:v["speed"])
        check(best["rates"] and best["speed"]>1,"winner")
        grid={r["mhz"]:r["setup"] for r in best["rates"]}
        x,y=(23.8,23.9) if b==32 else (24.2,24.3)
        check(grid[23.8]>0 and grid[x]>0>grid[y] and (grid[24]>0)==(b==33),"tight brackets")
        print("PASS",b,best["label"],round(best["model"]["mhz"],4),"MHz",round(best["model"]["us"],4),"us")
        outputs.append(dict(bits=b,best=rows.index(best),rows=rows))
    return outputs
if __name__=="__main__":
    data=calculate()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x") as f:json.dump(data,f,indent=1)
