"""Construct the single-file physical reader explorer from DEF-derived maps."""
from pathlib import Path
from score import HOME,REC,select,get,calculate,need
import sys,json
def render(preview=False):
    template=(HOME/"player.html.in").read_text(encoding="utf8")
    if preview:
        data=[]
        for b in (32,33):
            cases=[]
            for r in (2,4,8):
                case=select(b,r,True)
                if case is not None:cases.append(case)
            if cases:data.append(dict(bits=b,cases=cases,complete=len(cases)==3 and all(c['passes'] for c in cases)))
    else:
        data=calculate()
        need(data==get(HOME/"results.json"),"review drift")
    for current in data:
        for case in current["cases"]:
            case["map"]=get(REC/case.get("repair",{}).get("sub","layouts")/case["tag"]/"map.json")
    need(template.count("__DATA__")==1,"template")
    return template.replace("__DATA__",json.dumps(data,separators=(",",":"),ensure_ascii=True))
if __name__=="__main__":
    preview="--preview" in sys.argv
    target=HOME/("preview.html" if preview else "On-the-Wire.html")
    text=render(preview)
    if "--check" in sys.argv:need(text==target.read_text(encoding="utf8"),"stale viewer")
    else:
        with target.open("x",encoding="utf8",newline="\n") as f:f.write(text)
    print("PASS",len(text.encode("utf8")),"bytes")
