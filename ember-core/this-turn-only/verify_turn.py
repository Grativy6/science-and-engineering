"""Offline checks for the public two-turn circuit and visible pin histories."""
import argparse,json,re,subprocess as sp,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent

def require(ok,why):
    if not ok:raise ArithmeticError(why)

def check(data):
    control=json.loads((HERE.parent/"whole-model/signals.json").read_bytes())
    runs=data["runs"]
    require(len(runs)==2,"two runs")
    for i,r in enumerate(runs):
        base=control[1-i]
        require(base["input"]==100 and base["seed"]==990593 and base["fused"]==i,"control")
        require(r["tokens"]==base["tokens"] and r["cycles"]==base["cycles"],"original token path")
        require(len(r["pins"])==16,"sample count")
        for k,sample in enumerate(r["pins"]):
            power,write,ready,live,credit,ask,show,a,b,c=sample
            require(power==(1 if not i and k>=7 else 7),"cut")
            require(write==((4 if i else 7) if k==1 else 0),"seal write")
            require([a,b,c]==([0x1420]*3 if not i and k<2 else
                [0x1422,0x1422,0x1424 if i and k>=2 else 0x1422]),"seat words")
            require(credit==((4 if i else power) if 4<=k<8 else 0),"temporary grant")
            require(ask==(7 if i and k in (6,7) else 0),"terminal request")
            require(show==(4 if i and k==11 else 0),"display")
    require(data["counts"]==[1500,1408,1176,294,21,17],"cut coverage")
    require(data["words"]==[65536,465] and data["prior"]==1,"positive and negative controls")
    require(data["guard"]["samples"]==32 and data["guard"]["display_reachable"] and
            not data["guard"]["violation"],"bounded property")
    require(data["gaps"]==[[2**i,k,int(k==0)] for i in range(17) for k in range(3)],"pause controls")
    for mode in (0,1):
        cuts=data["cuts"][mode];steps=data["steps"][mode]
        require(len(steps)==len(cuts)==25,"cut positions")
        for k,(step,cut) in enumerate(zip(steps,cuts)):
            phase,q,credit,active,asks,shown,writes=step
            require(q==0x1420+2*(k>=2) and writes==int(k>=2),"commit")
            require(credit==active==int(4<=k<18),"lifetime")
            require(asks==int(mode and k>=18) and shown==int(mode and k>=21),"delivery")
            require(cut==[q,shown,shown,shown+1],"no carryover")
    html=(HERE/"This-Turn-Only.html").read_text(encoding="utf8")
    require(json.loads(re.search("const records=(.+?);",html).group(1))==data,"viewer contents")
    print("PASS two model traces,",sum(r["cycles"] for r in runs),"clocks, 50 cut points, 51 pause trials")

def rerun(data):
    from two import clock
    require(clock()==data["runs"],"fresh two-turn simulation")
    print("PASS every field from both Verilator runs matched")
    with tempfile.TemporaryDirectory(prefix="turn-only-") as tmp:
        for script in ("turncheck","gap"):
            path=Path(tmp)/(script+".json")
            sp.run([sys.executable,"-B",HERE/(script+".py"),path],check=True,timeout=460)
            out=json.loads(path.read_bytes())
            if script=="gap":
                require(out==data["gaps"],"fresh pause controls")
            else:
                for key in ("counts","words","prior","cuts","steps"):
                    require(out[key]==data[key],"fresh "+key)
                # Solver clause counts can vary with Yosys version.
                for key in ("samples","violation","display_reachable"):
                    require(out["guard"][key]==data["guard"][key],"fresh solver")
    print("PASS all directed outcomes and solver verdicts matched")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="Also run Verilator, Icarus and Yosys")
    opts=cli.parse_args()
    d=json.loads((HERE/"signals.json").read_bytes())
    check(d)
    if opts.clock:rerun(d)
