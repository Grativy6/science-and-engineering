"""Check the stored results or compile the reader experiments on Linux."""
from pathlib import Path
import sys,json,subprocess as sp,hashlib,tempfile
import measure,prefix
HOME=Path(__file__).resolve().parent
REC=HOME/"evidence"
def read(p):return p.read_text(encoding="utf8")
def get(p):return json.loads(read(p))
def need(c,k):
    if not c:raise ValueError(k)
def build(root,lib):
    for step,path in [("audit.py","audit"),("measure.py","."),("run.py","trials"),("history.py","history")]:
        args=[lib] if step=="audit.py" and lib else []
        sp.run([sys.executable,"-B",HOME/step,root/path,*args],cwd=HOME,check=True)
    for p in REC.rglob("*"):
        if not p.is_file():continue
        name=p.relative_to(REC)
        if name.as_posix()=="audit/mapping.json" and not lib:continue
        f=root/name
        if f.suffix==".json":need(get(f)==get(p),name)
        elif name.parts[0]!="audit":need(read(f)==read(p),name)
        else:need(read(f).splitlines()[:2]==read(p).splitlines()[:2],name)
    print("PASS requested rebuilds and reader outcomes",flush=True)
def check():
    results=[]
    for bits,R in ((32,865),(33,852)):
        pins=get(REC/"trials"/f"{bits}.json")
        for f in ("reader.cpp","receipt.sv","slot.sv"):
            need(hashlib.sha256(read(HOME/f).encode("utf8")).hexdigest()==pins[f],f)
        x={k:int(v) for k,v in [l.split() for l in read(REC/"trials"/f"{bits}.txt").splitlines()]}
        turns=bits+27+2*(2*R-1)+2304+6
        need(x==dict(fixtures=bits+27,samples=2*R-1,gaps=2*R-1,sign_cuts=2304,exact=1728,
              unknown=576,half=1152,collision=3,reused=3,reply=R,turns=turns),x)
        results.append(x)
    need("no model found: SUCCESS!" in read(REC/"audit/proof.txt"),"SAT")
    need("model found: FAIL!" in read(REC/"audit/control.txt"),"control")
    need(read(REC/"audit/cold.txt").splitlines()[:2]==["cold 3327 62208 1","cleanup 2048"],"cold")
    cost=get(REC/"audit/mapping.json")
    need(cost["registers"]==9 and sum(cost["types"].values())==cost["cells"]==125,"map")
    analysis=measure.analyze()
    need(json.loads(json.dumps(analysis))==get(REC/"analysis.json"),"recovery")
    traces=measure.check(get(REC/"traces.json"))
    print("PASS",len(traces),"RTL traces", {k:sum(v[k] for v in results) for k in results[0] if k!="reply"})
    return dict(traces=traces,past=prefix.inspect(REC/"history"))
def page(traces):
    text=read(HOME/"player.html.in")
    need(text.count("__ROWS__")==1,"template")
    return text.replace("__ROWS__",json.dumps(traces,separators=(",",":")))
if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rtl",action="store_true",help="Recompile both readers and repeat the circuit and SAT checks")
    cli.add_argument("--liberty",type=Path,help="Also remap the receipt circuit with the pinned library")
    args=cli.parse_args()
    if args.rtl or args.liberty:
        with tempfile.TemporaryDirectory(prefix="closed-") as t:
            build(Path(t),args.liberty.resolve() if args.liberty else None)
    need(page(check())==read(HOME/"Why-It-Closed.html"),"viewer drift")
    print("PASS Why It Closed")
