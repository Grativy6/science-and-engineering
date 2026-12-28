"""Review the compiled comparisons and the measured timing cases."""
from pathlib import Path
import json,re,sys
HERE=Path(__file__).resolve().parent
REC=HERE
Q=REC.parent/"quarter-turn"
S=REC.parent/"short-circuit"
def need(ok,name):
    if not ok:raise ValueError(name)
def get(p):return json.loads(p.read_bytes())
def result(label,b,rate=None,folder=REC):
    rows=get(folder/("replays.json" if folder==REC else "results.json"))[label]
    one,=[v for v in rows if v["bits"]==b and (rate is None or v.get("rate",v.get("slots",v.get("events")))==rate)]
    return one
def close(a,b,tol=.003):
    need(abs(a-b)<tol,(a,b))
def timing(b,turns):
    d=REC/"runs"/f"{b}x8"
    rows=get(d/"measurements.json")
    def row(n):return rows[n]
    n,logic,tree,mem,stop=(row(k) for k in ("netlist","logic","tree","pad","margin_change"))
    for name,sha in zip(["direct","tuned","buffered","margin"],[tree["before"],tree["after"],mem["hash"],stop["sha"]]):
        need(sha==n[name+".v"]["sha256"],name)
    need(n["cells"]==logic["comb"]+logic["ff"] and not logic["mismatches"],"gate count")
    peer=result("bench",b)
    need(logic["reply"]==turns+1 and logic["ready"]==peer["ready"] and logic["loads"]==peer["answers"],"gate cases")
    phases=[c+edge for edge in ("rise","fall") for c in "IEQT"]
    def trial(name):
        r=row(name)
        s=(d/(name+".rpt")).read_text()
        t=(d/(name+".tcl")).read_text()
        need("STA_OK" in s and not re.search("^Error",s,re.M),"STA")
        need(("5K_hvratio_1_1" in t)==(name!="margin_pins"),"wiring")
        need(t.count("create_clock -name")==4 and "set_false_path" not in t and "set_multicycle_path" not in t,"timing exceptions")
        for mode in ("hold","setup"):
            need(("set_clock_uncertainty -"+mode+" 0.050" in t)==(name not in ["raw","sweep"]),"guard")
        for j,k in enumerate("IEQT"):
            line=next(l for l in t.splitlines() if "create_clock -name "+k+" " in l)
            T,rise,fall=[float(v) for v in re.findall(r"\d+\.\d+",line)]
            close(T,r["period"],.000001)
            close(rise,T*j/8,.000001);close(fall,T*(j+4)/8,.000001)
        for side in ("max","min"):
            block=s.split("TOTAL "+side+"\n")[1].split("TOTAL")[0]
            values=[float(v.split()[-1]) for v in block.splitlines() if re.search(r"\d+\.\d+\s*$",v)]
            close(min(values),r[side]["slack"],1e-6)
        return r
    def pairs(name):
        z=trial(name)
        need(z["min"]["slack"]>0 and not z["slew_fails"],"hold / slew")
        need(sum(map(sum,z["banks"].values()))==logic["ff"]==n["flops"],"all registers")
        indexed={(r["launch"],r["capture"]):r for r in z["paths"]}
        need(len(z["paths"])==len(indexed)==64,"pairs")
        text=(d/(name+".rpt")).read_text()
        for i,a in enumerate(phases):
            for j,c in enumerate(phases):
                p=indexed[a,c]
                g=((j-i)%8 or 8)/8
                token="PAIR "+a[0]+" "+a[1:]+" "+c[0]+" "+c[1:]+"\n"
                part=text.split(token)[1].split("PAIR")[0].split("TOTAL")[0]
                vals=[float(l.split()[-1]) for l in part.splitlines() if l.startswith(p["start"]+" ") and p["end"] in l]
                close(min(vals),p["slack"],1e-6)
                close(p["fraction"],g,1e-8)
                close(p["delay"],z["period"]*g-p["slack"],1e-6)
                close(p["required"],p["delay"]/g,1e-6)
        w=max(indexed.values(),key=lambda a:a["required"])
        close(w["required"],z["required"],1e-6)
        close(z["max"]["slack"],min(p["slack"] for p in indexed.values()))
        return z,w
    raw,sweep,guard=[trial(k) for k in ("raw","sweep","guard")]
    need(raw['slew_fails']>0 and sweep["slew_fails"]==0,"tree repair")
    m,w=pairs("margin");pins,_=pairs("margin_pins")
    need(len(n["constant_endpoints"])==2 and m["warnings"]==1,"constants")
    need(w["fraction"]==.125,"adjacent")
    prior=get(S/"results.json")[b-32]
    old=prior["rows"][prior["best"]]
    tie=old["model"]["us"]*1000/turns
    slacks={}
    for name,p in [("bracket_fast",.99*m["required"]),("bracket_slow",1.01*m["required"]),("tie",tie),("six",1000/6)]:
        z=trial(name)
        close(p,z["period"],1e-6)
        close(z["max"]["slack"],min(p*t["fraction"]-t["delay"] for t in m["paths"]))
        need(z["min"]["slack"]>0 and not z["slew_fails"],"test")
        slacks[name]=z["max"]["slack"]
        need((slacks[name]>0)==(p>m["required"]),"bracket")
    need(slacks["bracket_fast"]<0<slacks["bracket_slow"],"setup")
    def key(k):return n["endpoints"][w[k].split("/")[0]].replace(chr(92),"")
    return dict(period=m["required"],mhz=1000/m["required"],us=turns*m["required"]/1000,
                before=old["model"]["us"],priorMHz=old["model"]["mhz"],priorCells=old["cells"],priorFF=old["flops"],
                tieMHz=1000/tie,minimum=m["min"]["slack"],guard=guard["min"]["slack"],slack=slacks,
                pinMHz=1000/pins["required"],pair=w["launch"]+" to "+w["capture"],path=w["delay"],
                launch=key("start"),capture=key("end"),cells=n["cells"],ff=n["flops"],gateTests=logic["loads"])

def compute(with_timing=True):
    out=[]
    for b in (32,33):
        data=result("measure",b);old=result("profile",b,folder=Q)
        for key in ("blocks","positions","packets","owner_checks","holes","ticks","counts"):
            need(data[key]==old[key],key)
        need(len(data["interval_hash"])==64,"profile digest")
        need(data["new_depth_sum"]<data["old_depth_sum"],"total depth")
        sections=[]
        for i,(x,y) in enumerate(zip(data["paths"],old["paths"],strict=True)):
            need(all(x[k]==y[k] for k in ("first","last","runs","live")),"partition")
            for j in range(3):
                dirs=data["ends"][i*3+j]
                rec=max(d for d in dirs if d)
                scan=x["runs"][j]
                need(rec[:2]==[x["peaks"][j],x["keys"][j]] and x["joint"][j]==scan+rec[0],"endpoint")
                sections.append(dict(route=i,piece=j+1,scan=scan,depth=rec[0],key=rec[1],reverse=bool(rec[5]),
                                     old=y["peaks"][j],family=rec[2],joint=x["joint"][j]))
        peak=max(v["joint"] for v in sections)
        need(peak==data["maximum"] and len(sections)==48 and sum(v["joint"]==peak for v in sections)==1,"peak")
        base=result("bench",b,2,Q)
        cases=[]
        for name,k,rate in [("Two edges","lower",2),("Four edges","lower",4),("Clock only","unchanged",8),
                            ("Old divider","walk",7),("Seven slots","seven",7),("Eight slots","bench",8)]:
            run=result(k,b,rate)
            need(all(base[f]==run[f] for f in ["loads","accepted","denied","answers","samples","divisions"]),"changed outputs")
            work=(old["maximum"] if k=="unchanged" else peak)+(30 if b==32 else 33)-int(k not in ("unchanged","walk"))
            tick=(work+rate-1)//rate+11
            need(work==run["private_steps"] and tick==run["reply"]==run["ready"]+9==run["capture"]+10,"count")
            cases.append(dict(name=name,rate=rate,work=work,tick=tick))
        need(cases[-1]["tick"]<256 and cases[-2]["tick"]<256,"strict")
        need((cases[-3]["tick"]==256)==(b==32),"seven-slot control")
        need(cases[1]["tick"]>255 and cases[2]["tick"]<256,"clock-only separation")
        for r in (7,8):
            runs,cut=[result(k,b,r) for k in ("deepest","cut")]
            need(len(runs["rows"])==48,"witnesses")
            for x,y,p in zip(runs["rows"],cut["rows"],sections,strict=True):
                need(x[0]==p["key"] and x[2]==p["scan"] and x[3]==x[5]==p["depth"],"full depth")
                need(x[:4]==y[:4] and x[4]==y[4]+1,"cut")
                if p["joint"]==peak:need(x[6]==1 and y[5]==0 and y[6]==0,"one short")
                else:need(x[5:]==y[5:],"unexpected loss")
            a=result("structure",b,r)
            need(a["lanes"]==1 and a["bytes"]==192 and len(a["by_edge"])==4,"design")
            need((a["by_edge"]["third"][0]==1)==(r==7),"idle arithmetic")
            d=result("damage",b,r)
            need(d["clean"]==32 and d["rejected"]==1536 and d["wrong_releases"]==0,"faults")
            pulse=result("pulse",b,r)
            need(pulse["faults"]==27 and pulse["adjacent"]>0 and pulse["reverse"]>0,"endpoints")
        ctrl=result("control",b,8)
        need(ctrl["comparisons"]==48*cases[-1]["work"] and ctrl["last_veto"] and ctrl["stale_blocked"] and ctrl["written"]==1,"control")
        sc=result("scalar",b)
        need(sc["heads"]==2048 and sc["codes"]==8192 and sc["groups"]==12*sc["widths"],"operators")
        out.append(dict(bits=b,cases=cases,sections=sections,oldSteps=base["private_steps"],oldTick=base["reply"],
            blocks=data["blocks"],positions=data["positions"],peak=peak,reverse=data["reversed"],splits=data["splits"],
            originalMean=data["old_depth_sum"]/data["positions"],mean=data["new_depth_sum"]/data["positions"],
            timing=timing(b,cases[-1]["tick"]-1) if with_timing else {}))
        print("PASS",b,[(v["work"],v["tick"]) for v in cases],out[-1]["timing"])
    return out
if __name__=="__main__":
    x=compute()
    if len(sys.argv)>1:
        with open(sys.argv[1],"x") as f:json.dump(x,f,indent=1)
