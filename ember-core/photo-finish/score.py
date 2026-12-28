"""Reconcile the same-work reader race with the full timing text and HDL evidence."""
from pathlib import Path
from functools import lru_cache
import json,re,sys
HOME=Path(__file__).resolve().parent
REC=HOME
BOTH=REC.parent/"both-ends"
def need(ok,name):
    if not ok:raise ValueError(name)
def near(x,y,tol=.003):
    need(abs(x-y)<=tol,(x,y))
@lru_cache(None)
def read(path):return json.loads(path.read_bytes())

def evidence(bits,r):
    base=BOTH if r==8 else REC
    d=base/"runs"/f"{bits}x{r}"
    rtl,=[v for v in read(BOTH/"replays.json")["bench" if r==8 else "lower"] if v["bits"]==bits and v["rate"]==r]
    steps=rtl["private_steps"]
    periods=rtl["reply"]-1
    need(periods==(steps+r-1)//r+10 and rtl["ready"]==rtl["reply"]-9,"protocol")
    n,logic,tree,pad,stop=[read(d/"measurements.json")[s] for s in ("netlist","logic","tree","pad","margin_change")]
    for filename,sha in zip(["direct","tuned","buffered","margin"],[tree["before"],tree["after"],pad["hash"],stop["sha"]]):
        need(n[filename+".v"]["sha256"]==sha,"netlist history")
    need(len(n["constant_endpoints"])==2,"constant exceptions")
    need(logic["comb"]+logic["ff"]==n["cells"] and logic["ff"]==n["flops"],"mapped coverage")
    need(logic["mismatches"]==0 and logic["loads"]==rtl["answers"] and logic["reply"]==rtl["reply"] and logic["ready"]==rtl["ready"],"gate playback")
    clocks={2:"I",4:"IQ",8:"IEQT"}[r]
    phases=[x+edge for edge in ["rise","fall"] for x in clocks]
    def report(name):
        z=read(d/"measurements.json")[name]
        t=(d/(name+".tcl")).read_text()
        s=(d/(name+".rpt")).read_text()
        need("STA_OK" in s and not re.search(r"^Error",s,re.M),"STA failure")
        need(z["rate"]==r and t.count("create_clock -name")==r//2 and
             "set_false_path" not in t and "set_multicycle_path" not in t,"clock exception")
        for term in ["set_clock_transition 0.020","set_input_transition 0.030","set_load 5.0","set_output_delay -clock I -max 0.200","set_input_delay -clock I -max 0.200"]:
            need(term in t,term)
        for test in ["hold","setup"]:
            need(("set_clock_uncertainty -"+test+" 0.050" in t)==(name not in ("raw","sweep")),"uncertainty")
        need(("5K_hvratio_1_1" in t)==(name!="margin_pins"),"wire model")
        for i,c in enumerate(clocks):
            line=next(l for l in t.splitlines() if "create_clock -name "+c+" " in l)
            T,rise,fall=[float(v) for v in re.findall(r"\d+\.\d+",line)]
            near(z["period"],T,1e-6);near(rise,T*i/r,1e-6);near(fall,T*(.5+i/r),1e-6)
        for side in ("min","max"):
            block=s.split("TOTAL "+side+"\n")[1].split("TOTAL")[0]
            vals=[float(x.split()[-1]) for x in block.splitlines() if re.search(r"\d+\.\d+\s*$",x)]
            near(min(vals),z[side]["slack"],1e-6)
        if name not in ("raw","sweep","guard"):
            need(z["min"]["slack"]>0 and not z["slew_fails"],"short path or transition")
        return z,s
    def phases_for(name):
        z,s=report(name)
        need(sum(sum(v) for v in z["banks"].values())==n["flops"],"clock banks")
        paths={(a["launch"],a["capture"]):a for a in z["paths"]}
        need(len(paths)==len(z["paths"])==r*r,"incomplete pairs")
        for i,a in enumerate(phases):
            for j,c in enumerate(phases):
                v=paths[a,c]
                fraction=((j-i)%r or r)/r
                text=s.split("PAIR "+a[0]+" "+a[1:]+" "+c[0]+" "+c[1:]+"\n")[1].split("PAIR")[0].split("TOTAL")[0]
                slacks=[float(l.split()[-1]) for l in text.splitlines() if l.startswith(v["start"]+" ") and v["end"] in l]
                near(min(slacks),v["slack"],1e-6)
                near(v["fraction"],fraction,1e-8)
                near(fraction*z["period"]-v["slack"],v["delay"],1e-6)
                near(v["delay"]/fraction,v["required"],1e-6)
        w=max(paths.values(),key=lambda x:x["required"])
        near(z["required"],w["required"],1e-6)
        near(min(p["slack"] for p in paths.values()),z["max"]["slack"])
        T=z["required"]
        return dict(ns=T,mhz=1000/T,us=T*periods/1000,minimum=z["min"]["slack"],
                    phase=w["launch"]+" → "+w["capture"],segment=w["delay"],fraction=w["fraction"]),w,z
    raw=report("raw")[0];sw=report("sweep")[0];guard=report("guard")[0]
    need(raw["slew_fails"] and not sw["slew_fails"] and sw["min"]["slack"]<0,"raw and short-path controls")
    model,w,m=phases_for("margin")
    pins,_,_=phases_for("margin_pins")
    need(m["warnings"]==1,"exception count")
    trials={}
    for name in (["bracket_slow","bracket_fast"]+(["middle","eight"] if r!=8 else [])):
        z=report(name)[0]
        if name.startswith("bracket"):
            near(z["period"],model["ns"]*(1.01 if name=="bracket_slow" else .99),1e-6)
            need((z["max"]["slack"]>0)==(name=="bracket_slow"),"wrong side")
        pred=min(v["fraction"]*z["period"]-v["delay"] for v in m["paths"])
        near(pred,z["max"]["slack"])
        trials[name]=dict(setup=z["max"]["slack"],minimum=z["min"]["slack"],us=z["period"]*periods/1000)
    def pin(k):return n["endpoints"][w[k].split("/")[0]].replace(chr(92),"")
    return dict(bits=bits,rate=r,private=steps,tick=rtl["reply"],periods=periods,model=model,pins=pins,
                launch=pin("start"),capture=pin("end"),tests=logic["loads"],cells=n["cells"],flops=n["flops"],
                guard=guard["min"]["slack"],trials=trials),rtl["samples"]

def compare(bits):
    runs=[evidence(bits,r) for r in (2,4,8)]
    cases=[a for a,samples in runs]
    need(len({v["private"] for v in cases})==1 and all(s==runs[0][1] for v,s in runs),"different arithmetic or answers")
    a,b,c=cases
    unchanged=read(BOTH/"runs"/f"{bits}x8"/"measurements.json")["sources"]
    for v in (a,b):
        other=read(REC/"runs"/f"{bits}x{v['rate']}"/"measurements.json")["sources"]
        need(set(other)==set(unchanged),"source inventory")
        need({k for k in other if other[k]!=unchanged[k]}=={"resolve.sv","top.sv","prefix.sv","skip.sv","windows.sv"},"clocked sources")
    paired=[v for v in read(REC/"paired.json") if v["bits"]==bits]
    previous=[v for v in read(BOTH/"replays.json")["control"] if v["bits"]==bits]
    need(paired[0]==previous[0] and [v["rate"] for v in paired+previous[1:]]==[2,4,8],"control identity")
    for v in paired+previous[1:]:
        need(v["comparisons"]==48*a["private"] and v["last_veto"] and v["stale_blocked"] and v["written"]==1,"aligned steps")
    need(all(v["private"]==a["private"] and v["tick"]==v["periods"]+1 for v in cases),"response time")
    saved=read(BOTH/"results.json")[bits-32]["timing"]
    near(c["model"]["us"],saved["us"],1e-6)
    mid=(a["model"]["us"]+b["model"]["us"])/2
    for x in [a,b]:
        for tag,t in (("middle",mid),("eight",c["model"]["us"])):
            trial=x["trials"][tag]
            near(trial["us"],t,1e-6)
            need((x["model"]["us"]<t)==(trial["setup"]>0),"tie control")
    main=sorted(cases,key=lambda x:x["model"]["us"])
    pins=sorted(cases,key=lambda x:x["pins"]["us"])
    print("PASS",bits,[(z["rate"],round(z["model"]["us"],5),round(z["pins"]["us"],5)) for z in main])
    return dict(bits=bits,cases=cases,midpoint=mid,order=[x["rate"] for x in main],
                pinOrder=[x["rate"] for x in pins],lead=main[1]["model"]["us"]-main[0]["model"]["us"])
def calculate():return [compare(b) for b in (32,33)]
if __name__=="__main__":
    results=calculate()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x") as f:json.dump(results,f,indent=1)
