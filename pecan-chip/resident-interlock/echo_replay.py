"""Offline record check and optional fresh hardware replay of The Old Echo."""
from pathlib import Path
import sys,subprocess as sp,tempfile,json,hashlib
from echo_build import HERE,SHIFT,CORE,TESTS,need,sha
from echo_report import load
ROOT=SHIFT/"echo-02"
RECORDS=ROOT/"build2"
TRACES=ROOT/"traces1"
TOOLS=HERE.parent/"resident-interlock"/"invoke.py"
def text(p):return p.read_text(encoding="utf8")
def check():
    ids=load(RECORDS/"sources.json")["files"]
    for p in CORE+[HERE/"echo_pair.sv",HERE/"echo_test.sv"]:need(ids[p.name]==sha(p),p.name)
    index=load(RECORDS/"prior.json")
    for k,row in index.items():need(sha(SHIFT/"echo-01"/f"cases-{k}.txt")==row["sha"],k)
    need(sum(v["rows"] for v in index.values())==336,"first run")
    tests=load(RECORDS/"proof.json")
    for name,left,right,use,prove in TESTS:
        item=tests[name]
        need((left,right,use)==(item["left"],item["right"],item["property"]),name)
        report=text(RECORDS/f"{name}.txt")
        if prove:
            need("Property proved." in report and "Status = 1" in report and item["result"]=="proved",name)
        else:
            need("Status = 0" in report and f"asserted in frame {item['frame']}." in report,name)
    for k in ("shared","changed_scope","no_neutral"):
        log=text(TRACES/f"{k}-prefix.txt")
        need(f"-seq {tests[k]['frame']} " in log and "no model found: SUCCESS!" in log,k)
    frames=load(TRACES/"episodes.json")
    need(len(frames["episodes"])==200 and frames["frames"]==4280 and frames["source"]==sha(HERE/"echo_trace.sv"),"trace count")
    need(len(set(tuple(r) for r in frames["suffixes"].values()))==4,"four-state lower bound")
    data=load(ROOT/"display.json")
    need(data["suffixes"]==frames["suffixes"] and len(data["panels"])==10,"viewer panels")
    for t,panel in enumerate(data["panels"]):
        for h,pair in enumerate(panel):
            for x in pair:
                ref=frames["episodes"][f"{x['mode']}.{t}.{h}"]
                need(x["samples"]==ref["trace"] and x["blink"]==ref["starts"] and x["spent"]==ref["spent"],"viewer result")
                need(len(x["inside"])==len(ref["trace"]),"debug alignment")
    print("PASS 336 prior cases, 200 timelines, 4280 samples, 40 displayed traces and four distinct response signatures")
    print("PASS",sum(p[-1] for p in TESTS),"invariants,",sum(not p[-1] for p in TESTS),"witnesses, three minimal frame bounds")
    return data
def build():
    with tempfile.TemporaryDirectory(prefix="echo-replay-") as td:
        d=Path(td);b=d/"build";r=d/"traces";p=d/"display.json"
        for step,args in [("echo_build.py",[b]),("echo_report.py",[r,b]),("echo_scope.py",[r,p])]:
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/step,*args],check=True,cwd=HERE,timeout=205)
        for name in ("sources","prior","proof","cost"):
            need(load(b/f"{name}.json")==load(RECORDS/f"{name}.json"),name)
        need(sha(r/"episodes.json")==sha(TRACES/"episodes.json") and sha(p)==sha(ROOT/"display.json"),"samples")
        print("PASS fresh tools, controller comparisons, estimates, state probes and shortest traces")
def page():
    data=check()
    src=text(HERE/"echo.in")
    need(src.count("__PANELS__")==1,"template")
    return src.replace("__PANELS__",json.dumps(data,separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:build()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("echo_replay.py [--all | --write]")
    html=page()
    path=HERE/"index.html"
    if "--write" in sys.argv:
        with path.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(path)==html,"viewer drift")
    print("PASS viewer",len(html.encode("utf8")),"bytes")
