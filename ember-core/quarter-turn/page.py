"""Cross-check the measured schedules and embed the compact, offline viewer."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"both-edges"


def read(name,base=NOW):
    return json.loads((base/"results.json").read_bytes())[name]


def need(ok,why):
    if not ok:raise ValueError(why)


def data():
    out=[]
    for i,bits in enumerate((32,33)):
        def pair(name):return read(name)[2*i:2*i+2]
        new,old,cost,tests,short,ctrl,rom,walk=map(pair,
            ("bench","separate","structure","witness","cut","control","damage","order"))
        prior=read("timing",OLD)[2*i+1]
        p,late=read("profile")[i],read("late")[i]
        need(old[0]["private_steps"]==prior["private_steps"] and old[0]["reply"]==prior["reply"],"baseline")
        need(new[0]["samples"]==new[1]["samples"]==old[1]["samples"]==old[0]["samples"]==prior["samples"],"old owners")
        need(new[1]["reply"]<512<new[0]["reply"],"two goals")
        need(new[0]["private_steps"]==new[1]["private_steps"]==p["maximum"]+(30,33)[i],"logical work")
        need(len(p["paths"])==16 and all(len(v["joint"])==3 for v in p["paths"]),"routes")
        need(tests[0]["rows"]==tests[1]["rows"] and short[0]["rows"]==short[1]["rows"],"witness agreement")
        samples=[]
        for j,(r,z) in enumerate(zip(tests[0]["rows"],short[0]["rows"],strict=True)):
            key,k,scan,peak,room,found,armed,answer=r
            v=p["paths"][j//3]
            need([key,scan,peak]==[v[q][j%3] for q in ("keys","runs","peaks")],"section")
            need(r[:4]==z[:4] and room+scan==p["maximum"] and z[4]==room-1 and found==peak,"budget")
            tight=scan+peak==p["maximum"]
            need(armed==int(k>0) and z[6]==int(k>0 and not tight) and z[5]==(0 if tight else peak),"cut")
            samples.append(dict(id=key,scan=scan,peak=peak,pad=room-peak,valid=armed,short=z[6],
                                type=v["types"][j%3],answer=answer))
        for a in (0,1):
            rate=2+2*a
            for row in (new[a],old[a]):
                need(row["rate"]==rate and row["bits"]==bits and row["shared"]==(row is new[a]),"clock")
                need((row["private_steps"]+rate-1)//rate+1==row["capture"]==row["ready"]-1==row["reply"]-10,"handoff")
                need(row["answers"]==len(row["samples"]) and row["accepted"]+row["denied"]==row["loads"],"cases")
            y=cost[a]
            need(y["rom"]==dict(SIZE=16,WIDTH=96,RD_PORTS=1,WR_PORTS=0) and y["bytes"]==192 and y["lanes"]==1,"guide")
            need(sum(sum(v) for v in y["by_edge"].values())==y["reg_total"] and len(y["by_edge"])==1+a,"flops")
            need(rom[a]["clean"]==32 and rom[a]["rejected"]==1536 and rom[a]["wrong_releases"]==0,"read faults")
            need(ctrl[a]["comparisons"]==new[a]["private_steps"]*48 and ctrl[a]["last_veto"]
                 and ctrl[a]["written"]==1 and ctrl[a]["withdrawals"]==3*ctrl[a]["cuts"],"controls")
            need(walk[a]["maximum"]==p["maximum"] and walk[a]["positions"]==p["positions"],"order")
        need(late["tests"][0][3]==new[1]["reply"] and late["tests"][-1][3]==new[0]["reply"],"missing Q")
        def timing(trial):
            return [{k:r[k] for k in ("reply","ready","private_steps","capture")} for r in trial]
        out.append(dict(bits=bits,new=timing(new),old=timing(old),peak=p["maximum"],
                        budget=old[0]["private_steps"]-(30,33)[i],
                        rows=samples,clock=late,regs=[v["reg_total"] for v in cost],
                        example=prior["samples"][0][0],points=ctrl[1]["comparisons"]))
    return out


if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    model=(HERE/"player.html.in").read_text(encoding="utf8")
    need(model.count("@DATA@")==1,"template")
    html=model.replace("@DATA@",payload)
    f=HERE/"Quarter-Turn.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    else:need(f.read_text(encoding="utf8")==html,"stale viewer")
    print("PASS both schedules, two clock choices, 96 section witnesses and 164 delayed-Q runs")
