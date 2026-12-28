"""Check saved evidence or rerun the compiled simulations."""
from pathlib import Path
import sys,json,tempfile,subprocess as sp,hashlib
import model,scenes
HOME=Path(__file__).resolve().parent
REC=HOME/"evidence"
def get(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_text(encoding='utf8').encode('utf8')).hexdigest()
def need(v,label):
    if not v:raise ValueError(label)
def build(root,lib):
    def run(script,name,*args):
        sp.run([sys.executable,"-B",HOME/script,root/name,*args],cwd=HOME,check=True)
    run("model.py","audit.json")
    if lib:run("cost.py","cost.json",lib)
    run("run.py","final")
    for f in sorted(root.rglob("*")):
        if f.is_file():
            expected=REC/f.relative_to(root)
            if f.suffix==".json":need(get(f)==get(expected),f.name)
            else:need(f.read_text()==expected.read_text(),f.name)
    print("PASS fresh runs and source pins",flush=True)
def check():
    audit=get(REC/"audit.json")
    need(audit["rtl"]==dict(comparisons=23040,cold=65536),"controller counts")
    need(audit["graph"]==model.explore(),"graph")
    need(audit["controls"]==model.negative(),"controls")
    need(audit["recovery"]==json.loads(json.dumps(model.progress())),"recovery")
    need(audit["rtl_sha"]==sha(HOME/"mailbox.sv"),"controller")
    cost=get(REC/"cost.json")
    need(cost["registers"]==5 and sum(cost["types"].values())==cost["cells"]==67,"mapping")
    for bits,R in ((32,865),(33,852)):
        d=REC/"final"
        pins=get(d/f"{bits}.json")
        for file in ("reader.cpp","mailbox.sv"):need(sha(HOME/file)==pins[file],file)
        result={k:int(v) for k,v in [l.split() for l in (d/f"{bits}.txt").read_text().splitlines()]}
        expected=dict(fixtures=bits+27,samples=R*2-1,gaps=R*2-1,rail_cuts=15,write_cuts=3072,eight_cuts_then_fresh=3,replacement=2,reply=R)
        need(all(result[k]==v for k,v in expected.items()),result)
        print("PASS",bits,result)
    traces=scenes.all_scenes()
    need(len(traces)==54 and all(s[-1][9]==1 for s in traces.values()),"timelines")
    print("PASS",len(traces),"timelines,",sum(map(len,traces.values())),"frames,",audit["graph"])
    print("Controls",scenes.controls())
    return dict(stages=scenes.STAGES,rails=scenes.RAILS,traces=traces)
def page(data):
    html=(HOME/"player.html.in").read_text(encoding="utf8")
    need(html.count("__DATA__")==1,"template")
    return html.replace("__DATA__",json.dumps(data,ensure_ascii=False,separators=(",",":")))
if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rtl",action="store_true",help="Recompile and exercise the controller and both readers")
    cli.add_argument("--liberty",type=Path,help="Also remap the controller using this pinned cell library")
    args=cli.parse_args()
    if args.rtl or args.liberty:
        with tempfile.TemporaryDirectory(prefix="heard-") as wd:
            build(Path(wd),args.liberty.resolve() if args.liberty else None)
    need(page(check())==(HOME/"Until-Heard.html").read_text(encoding="utf8"),"viewer drift")
    print("PASS Until Heard")
