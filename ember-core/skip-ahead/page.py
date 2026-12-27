"""Offline player. Read the final controlled experiments and the original baseline."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent



def read(group,name):
    root=HERE if group=="skip-ahead" else HERE.parent/group
    return json.loads((root/"results.json").read_bytes())[name]


def need(ok,why):
    if not ok:raise ValueError(why)


def assemble():
    baseline=read("first-light","final-build")
    previous=read("first-light","measure")
    scans,replay,product,net,alias=[read("skip-ahead",k) for k in
                          ("compare","restart","exhaust","netlist","word")]
    before_net=read("first-light","structure")
    charts=[]
    for i,bits in enumerate((32,33)):
        old,new=baseline[i],scans[i]
        prior,now=previous[i]["trials"],replay[i]["trials"]
        probe=product[i]
        need(all(v["bits"]==bits for v in (old,new,product[i],net[i],alias[i],replay[i])),"format")
        need(old["counts"]==new["counts"] and old["positions"]==new["positions"],"same stream")
        need(old["ticks"][:8]==new["ticks"][:8] and probe["ticks"]==new["ticks"][-1],"prefix")
        need(len(prior)==len(now)==i+11,"original examples")
        saved=old["walk_done"]-new["walk_done"]
        for a,b in zip(prior,now):
            need(all(a[k]==b[k] for k in ("id","case","stock","capacity","mode","job","result")),"outcome")
            need(all(a[k]-b[k]==saved for k in ("scan","decoded","armed","request","reply")),"saved ticks")
        need(alias[i]["trace"]["armed"]==now[0]["armed"],"same word timing")
        charts.append(dict(bits=bits,original=prior[0]["armed"],ready=now[0]["armed"],
                           receipt=now[0]["reply"],crateBefore=old["ticks"][-1],crateAfter=probe["ticks"],
                           emitted=new["blocks"],product=probe,alias=alias[i],tally=len(now),
                           opsBefore=sum(before_net[i]["operations"].values()),
                           opsAfter=sum(net[i]["operations"].values())))
    source=(HERE/"bench.html.in").read_text(encoding="utf8")
    need(source.count("%%CHARTS%%")==1,"template")
    return source.replace("%%CHARTS%%",json.dumps(charts,separators=(",",":")))


if __name__=="__main__":
    data=assemble()
    if sys.argv[1:]==["--check"]:
        need((HERE/"Skip-Ahead.html").read_text(encoding="utf8")==data,"outdated replay")
        print("PASS linked hardware evidence, same outcomes, intervals and complete startup deltas")
    elif len(sys.argv)==2:
        with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:f.write(data)
    else:raise SystemExit("Pass a fresh output path or --check")
