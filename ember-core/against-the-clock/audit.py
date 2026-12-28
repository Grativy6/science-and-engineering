"""Audit retained timing, gate playback and cycle counts without rerunning synthesis."""
import sys, json, math, re, hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
DATA=HERE
Q=HERE.parent/"quarter-turn"


def check(condition,what):
    if not condition:
        raise ValueError(what)


def read(path):
    return json.loads(path.read_bytes())


def near(a,b,tolerance=0.003):
    check(abs(a-b)<=tolerance,(a,b))


def path_budget(report,rate):
    clock=["Irise","Qrise","Ifall","Qfall"][::4//rate]
    paths=report["paths"]
    check({(p["launch"],p["capture"]) for p in paths}==
          {(x,y) for x in clock for y in clock}, "missing edge pairs")
    for p in paths:
        gap=((clock.index(p["capture"])-clock.index(p["launch"]))%rate or rate)/rate
        near(gap,p["fraction"],1.e-9)
        near(p["delay"],gap*report["period"]-p["slack"],.000001)
        near(p["required"],p["delay"]/gap,.000001)
    worst=max(paths,key=lambda v:v["required"])
    near(report["required"],worst["required"],.000001)
    near(report["max"]["slack"],min(p["slack"] for p in paths),.000003)
    check(report["slew_fails"]==0 and report["min"]["slack"]>0,"hold/transition")
    return worst


def audit(bits,rate,bench):
    folder=DATA/"runs"/f"{bits}x{rate}"
    rows=read(folder/"measurements.json")
    def row(s):return rows[s]
    n,raw,tree,sw,guard,label,mem,logic=(row(x) for x in
       ("netlist","raw","tree","sweep","guard","margin_change","pad","logic"))
    m,pins=row("margin"),row("margin_pins")
    w=path_budget(m,rate)
    pinworst=path_budget(pins,rate)
    check(raw["min"]["slack"]<0 and raw["slew_fails"]>0,"unrepaired control")
    check(sw["min"]["slack"]<0 and not sw["slew_fails"],"fanout-only control")
    check(guard["min"]["slack"]<0 and guard["max"]["slack"]>0,"tight deassertion")
    check(tree["before"]==n["direct.v"]["sha256"] and tree["after"]==n["tuned.v"]["sha256"]
          and mem["hash"]==n["buffered.v"]["sha256"] and label["sha"]==n["margin.v"]["sha256"],"netlist lineage")
    check(m["rate"]==rate and len(m["banks"])==rate//2 and
          sum(sum(z) for z in m["banks"].values())==n["flops"]==logic["ff"],"register coverage")
    check(m["warnings"]==1 and len(n["constant_endpoints"])==2,"exception count")
    check(logic["ff"]+logic["comb"]==n["cells"] and logic["loads"]==bench["answers"]
          and logic["reply"]==bench["reply"] and logic["ready"]==bench["ready"]
          and logic["mismatches"]==0,"functional controls")
    for name in ("raw","sweep","guard","margin","bracket_fast","bracket_slow","margin_pins"):
        t=(folder/(name+".rpt")).read_text()
        check("STA_OK" in t and not re.search(r"(?m)^Error",t),name)
        tcl=(folder/(name+".tcl")).read_text()
        check(("set_clock_uncertainty -hold 0.050" in tcl)==(name not in ("raw","sweep")),"guard")
        check(("set_wire_load_model" in tcl)==(name!="margin_pins"),"wire")
        check(tcl.count("create_clock -name")==rate//2,"clocks")
        check("set_false_path" not in tcl and "set_multicycle_path" not in tcl,"unexpected relaxation")
        for side in ("max","min"):
            block=t.split("TOTAL "+side+"\n")[1].split("TOTAL")[0]
            last_values=[float(line.split()[-1]) for line in block.splitlines()
                         if re.search(r"\d+\.\d+\s*$",line)]
            near(min(last_values),row(name)[side]["slack"],.000001)
    br=[]
    for name,factor in [("bracket_slow",1.01),("bracket_fast",.99)]:
        test=row(name)
        near(test["period"],m["required"]*factor,.000001)
        near(test["max"]["slack"],min(test["period"]*p["fraction"]-p["delay"] for p in m["paths"]))
        check(test["min"]["slack"]>0 and test["slew_fails"]==0,"bracket validity")
        check((test["max"]["slack"]>0)==(factor>1),"bracket control")
        br.append([test["period"],test["max"]["slack"],test["min"]["slack"]])
    elapsed=bench["reply"]-1
    def numbers(r):
        t=r["required"]
        return dict(ns=t,mhz=1000/t,us=elapsed*t/1000)
    def fn(pin):return n["endpoints"][pin.split("/")[0]].replace(chr(92),"")
    result=dict(bits=bits,events=rate,cells=n["cells"],flops=n["flops"],tests=logic["loads"],
                periods=elapsed,reply=elapsed+1,ready=bench["ready"],steps=bench["private_steps"],
                model=numbers(m),pins=numbers(pins),pinphase=pinworst["launch"]+" to "+pinworst["capture"],
                pinfraction=pinworst["fraction"],pin_segment=pinworst["delay"],phase=w["launch"]+" to "+w["capture"],
                start=fn(w["start"]),end=fn(w["end"]),fraction=w["fraction"],segment_ns=w["delay"],
                guard_min=guard["min"]["slack"],margin_min=m["min"]["slack"],raw_min=raw["min"]["slack"],
                workpoint=m["period"],margin_setup=m["max"]["slack"],test_slacks=br,raw_slew=raw["slew_fails"],
                repairs=tree["buffers"]+mem["added"]+label["extra"],pairs=len(m["paths"]))
    print("PASS",bits,rate,round(result["model"]["mhz"],4),"MHz",round(result["model"]["us"],4),"us",result["start"],result["end"])
    return result


def calculate():
    for name in ("calibration","source-manifest"):
        check(read(DATA/(name+".json"))==read(DATA/("repeat-"+name+".json")),"fresh input mismatch")
    check(read(DATA/"divider.json")["tests"]==225620,"division checks")
    cases=read(Q/"results.json")["bench"]
    results=[audit(c["bits"],c["rate"],c) for c in cases]
    for a,b in zip(results[::2],results[1::2]):
        check(a["events"]==2 and b["events"]==4 and a["bits"]==b["bits"],"order")
        check(a["steps"]==b["steps"],"different active steps")
    return results


if __name__=="__main__":
    result=calculate()
    if len(sys.argv)>1:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)
