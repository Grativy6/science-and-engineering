"""Verify the public replay with optional fresh hardware and solver runs."""
from pathlib import Path
import argparse,json,re
HERE=Path(__file__).resolve().parent

def need(condition,reason):
    if not condition:raise ArithmeticError(reason)

def verify(d):
    older=json.loads((HERE.parent/"this-turn-only/signals.json").read_bytes())
    for mode,name in enumerate(("quiet","question")):
        r=d[name]
        prior=older["runs"][mode]
        need(r["mode"]==mode and r["cycles"]==prior["cycles"] and r["ids"]==prior["tokens"],"baseline")
        need(len(r["samples"])==9,"window")
        for k,row in enumerate(r["samples"]):
            need(row["spend"]==3*mode*(k==1) and row["display"]==3*mode*(k==4)
                 and row["in_mail"]==6 and row["ask"]==7*mode*(k==0),"lanes")
    cr=d["proof"]
    need(cr["cones"][0]["observed_register_bits"]>0,"state")
    need(len(cr["cones"])==2 and all(r["inputs"]==r["visible"]==158 and not any(r["control_paths"].values())
                 for r in cr["cones"]),"dependency paths")
    need([t["witness"] for t in cr["results"]]==[False,True,False,True] and
         "tempinduct" in cr["results"][0]["query"],"queries")
    tests=d["replay"]
    need(tests["counts"]==[1240,64,24,19,1000,500] and
         tests["race"]==[[0,0,1],[1,1,0]],"controls")
    need(tests["cuts"]==[[k,int(k>=19),int(k>=17),1+int(k>=19)] for k in range(24)],"cuts")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock",action="store_true",help="Recompile the model, run the control tests and repeat the solver queries")
    args=parser.parse_args()
    saved=json.loads((HERE/"signals.json").read_bytes())
    verify(saved)
    view=(HERE/"Just-the-Messenger.html").read_text(encoding="utf8")
    need(json.loads(re.search("const data=(.+?);",view).group(1))==saved,"viewer")
    print("PASS two recorded model paths, replay control and offline viewer",flush=True)
    if args.clock:
        import tempfile
        from model import clock
        import replay,proof
        runs=clock()
        need(runs==[saved["quiet"],saved["question"]],"model outputs")
        print("PASS every signal sample and token from both public runs matched",flush=True)
        with tempfile.TemporaryDirectory(prefix="messenger-controls-") as folder:
            need(replay.test(Path(folder))==saved["replay"],"directed controls")
        with tempfile.TemporaryDirectory(prefix="messenger-solver-") as folder:
            checked=proof.proof(Path(folder))
            need(checked["results"]==saved["proof"]["results"],"solver verdicts")
            need(all(not any(q["control_paths"].values()) and q["visible"]==q["inputs"]==158
                     for q in checked["cones"]),"dependencies")
        print("PASS three gate lanes, replay controls, induction and bounded queries")
