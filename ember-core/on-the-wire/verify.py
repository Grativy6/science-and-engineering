"""Review the measured layouts using only the standard library. No extraction needed."""
from pathlib import Path
from hashlib import sha256
from score import HOME, REC, need, get
from page import render

def check():
    with (HOME/"measurements.zip").open("rb") as f:
        need(sha256(f.read()).hexdigest()=="80cec65204751e20dfe73673e602e0349c7160d5bbd746c83bd6472324f35491","archive identity")
    checked=0
    for section in ("layouts","repaired","revision-2","revision-3"):
        for d in (REC/section).iterdir():
            pin=get(d/"manifest.json")
            for f in d.iterdir():
                if f.name!="manifest.json":
                    need(sha256(f.read_bytes()).hexdigest()==pin["logs"][f.name],f.name)
            checked+=1
    need(checked==12,"incomplete series")
    need(render()==(HOME/"On-the-Wire.html").read_text(encoding="utf8"),"viewer drift")
    rows=get(HOME/"results.json")
    need([row["order"] for row in rows]==[[2,4,8],[2,8,4]],"order")
    need(all(r["complete"] for r in rows) and len(rows[1]["common"])==2,"signs")
    for name,target in (("tests",357),("inputs",5041612),("outputs",453)):
        need(sum(c[name] if name=="tests" else c["signature"][name] for r in rows for c in r["cases"])==target,name)
    print("PASS 12 routing attempts, six final layouts, 357 replies, 5,041,612 input pins and 453 outputs. Viewer matches.")
if __name__=="__main__":check()
