"""Review the saved comparisons or recompile them in scratch on Linux."""
from pathlib import Path
import hashlib,json,sys,subprocess as sp,tempfile,re
HOME=Path(__file__).resolve().parent
ROOT=Path(__import__("os").environ["PECAN_DATA"])/"still"
D=ROOT/"verified"
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(f):return json.loads(f.read_bytes())
def read(f):return f.read_text(encoding="utf8")
def need(ok,why):
    if not ok:raise ValueError(why)
def check():
    info=get(D/"audit.json")
    for k,v in info["source"].items():
        p=HOME/k
        if k=="pin_gate.sv":p=HOME.parent/"last-pulse"/k
        if k=="seat_reader.sv":p=HOME.parent/"save-my-seat"/k
        need(sha(p)==v,k)
    from paired import desk_pairs
    need(desk_pairs()==get(D/"cards.json"),"public pairs")
    for name in ("origin","styles","legacy","helpers","no_pin","proxy"):
        text=read(D/(name+".txt"))
        need(("model found: FAIL!" if name in ("no_pin","proxy") else "no model found: SUCCESS!") in text,name)
    lines=read(D/"traces.txt").splitlines()
    cases=[list(map(int,line.split()[1:])) for line in lines if line.startswith("scene ")]
    need([c[0] for c in cases]==list(range(13)),"scenarios")
    for i,start,end,w,b,e,word in cases:
        need(w==(i in [0,1,7,8,9,10]) and word==0x1401+w,(i,"word"))
        need(b==(i in [0,1,10]),(i,"blink"))
        need(e==(2 if b else 1 if i==9 else 4 if i in [7,8,11] else 0),(i,"decision"))
    need(lines[13:18]==["tags 8192 correct 1","identity_values 768 helper_trials 131072",
        "scope 8 stale 3 changes 24 unseen_replacement 1","cuts 4 bad_readback 1 question_pairs 4",
        "PASS checks 2101500 different_drafts 2096868"],"test coverage")
    ports={"helper","draft_a","draft_b"}
    for k,q in info["cones"].items():need(set(q)==ports if k=="draft" else not ports.intersection(q),k)
    costs=info["estimates"]
    need(costs["resident_compare"]["cells"]==7 and costs["home"]["ff"]==29 and costs["published"]["cells"]==277,"cost")
    print("PASS 13 scenes, 131072 paired helper trials, 8192 tags, 768 identity values, 24 changes, 4 recorded question pairs")
    print("PASS four bounded results, two negative controls, isolated draft cone and original benchmark")
    return dict(rows=cases,cost=costs)
def build():
    with tempfile.TemporaryDirectory(prefix="private-origin-") as wd:
        tools=HOME.parent/"resident-interlock"/"invoke.py"
        out=Path(wd)/"fresh"
        sp.run([sys.executable,"-B",tools,sys.executable,"-B",HOME/"run.py",out],check=True,cwd=HOME)
        for f in D.iterdir():
            if f.is_file():need(f.read_bytes()==(out/f.name).read_bytes(),f.name)
        print("PASS fresh compilation and comparison")
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:build()
    elif sys.argv[1:] not in [[],["--write"]]:raise SystemExit("replay.py [--all | --write]")
    t=read(HOME/"player.html.in")
    need(t.count("__LAB__")==1,"data")
    output=t.replace("__LAB__",json.dumps(check(),separators=(",",":")))
    target=HOME/"Still-Ember.html"
    if "--write" in sys.argv:
        with target.open("x",encoding="utf8",newline="\n") as h:h.write(output)
    need(output==read(target),"page")
    print("PASS viewer",len(output.encode("utf8")),"bytes")
