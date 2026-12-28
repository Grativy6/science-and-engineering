"""Read, audit and bind precomputed one-button histories. No model or device access."""
from pathlib import Path
import sys,json,subprocess as sp,tempfile
from review_build import HERE,NAMES,verify_case,need,sha
from button_data import parse,choose
ROOT=Path(__import__("os").environ["PECAN_DATA"])/"lab/preview-01"
TOOLS=HERE.parent/"resident-interlock"/"invoke.py"
def text(p):return p.read_text(encoding="utf8")
def get(p):return json.loads(p.read_bytes())
def check(base=ROOT):
    rec=base/"complete";sur=base/"surface1"
    meta=get(rec/"record.json")
    parent=HERE.parent
    for name,pin in meta["source"].items():
        path=HERE/name
        if name=="seat_reader.sv":path=parent/"save-my-seat"/name
        if name in ("ember_port.sv","still_ember.sv"):path=parent/"still-ember"/name
        need(pin==sha(path),path)
    cases=get(rec/"scenes.json")
    verify_case(cases)
    for i,name in enumerate(NAMES):
        raw=text(rec/(name+"-pins.txt"))
        need(parse(raw,i,30)==cases[name],name)
    normal=text(rec/"bound-pins.txt")
    for line in ("labels 6 378","schedules 792 successes 258","interventions 504 denials 72",
                 "overwrites 180","cuts_and_swaps 72","PASS 0 1932 144288"):
        need(line in normal,line)
    need(len(meta["formal"])==18,"count")
    for key,v in meta["formal"].items():
        log=text(rec/(key+".txt"))
        if key in ("monitor","paired","same_seen"):
            need("Property proved." in log and "Status = 1" in log and v["frame"] is None,key)
        else:need(f"asserted in frame {v['frame']}" in log and "Status = 0" in log,key)
    panel=get(sur/"surface.json")
    for k in ("surface_test.svh","panel_link.sv"):
        need(sha(HERE/k)==panel["inputs"][k],k)
    wiring=[]
    for z in panel["tests"]:
        report=text(sur/f"test-{z['encoder']}-{z['echo']}.txt")
        raw=[list(map(int,line.split()[1:])) for line in report.splitlines() if line.startswith("wiring ")]
        need(len(raw)==384 and len({tuple(r[:2]) for r in raw})==384,"missing crossed panels")
        for i,j,phys,feedback,spent,y in raw:
            need(y==(1<<i if z["echo"] or j==(1<<i) else 0) and spent==bool(y),"wiring")
        if not z["encoder"]:wiring.append(raw)
        if not z["echo"]:
            words=[[None]*12 for _ in range(64)]
            for line in report.splitlines():
                if line.startswith("suffix "):
                    i,j,extra,val=map(int,line.split()[1:])
                    words[j][2*i+extra]=int(bool(val))
            need(words==z["words"] and len({tuple(x) for x in words})==z["classes"],"suffix")
    for k in (1,2,3):
        log=text(sur/f"link-{k}.txt")
        need(("Status = 1" if k<3 else "Status = 0") in log,"link proof")
    button=choose(get(base/"button.json")["data"])
    sizes=get(base/"cost.json")["costs"]
    need([s["width"] for s in sizes]==[6,3,2]*2,"sizes")
    print("PASS 1932 timed cases, 240 comparison runs, 1040 selectable histories, 384 display conditions per link")
    print("PASS 3 panel and 2 link invariants, 6 positive and 9 panel counterexamples plus a broken blank encoding")
    return dict(button=button,wiring=wiring,cost=meta["cells"],sizes=sizes)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="button-replay-") as td:
        base=Path(td)
        for name,target in [("review_build.py","complete"),("surface.py","surface1"),("link_cost.py","cost.json"),("button_data.py","button.json")]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/name,base/target],cwd=HERE,timeout=170,check=True)
        need(check()==check(base),"different outputs")
        for f in ("complete/record.json","surface1/surface.json","cost.json","button.json"):
            need(get(base/f)==get(ROOT/f),f)
        print("PASS fresh build, all measured pin traces, symbolic replay and separate receiver mapping")
def page():
    s=text(HERE/"review.in");need(s.count("__DATA__")==1,"template")
    return s.replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("review_results.py [--all | --write]")
    html=page();f=HERE/"One-Button.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
