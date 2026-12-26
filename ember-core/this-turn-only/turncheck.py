"""Finite checks on unmodified PECAN dependencies and this turn adapter."""
from pathlib import Path
import json,re,shutil,subprocess as sp,sys,tempfile
HERE=Path(__file__).resolve().parent
COMMON=["../../pecan-chip/save-my-seat/seat_reader.sv","../../pecan-chip/the-last-word/dock_owner.sv",
        "../may-i-ask/ask_port.sv","turn_guard.sv"]
BOUND=32


def require(ok,why):
    if not ok:raise ArithmeticError(why)


def run(*cmd):
    r=sp.run(cmd,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=180,text=True)
    if r.returncode:raise RuntimeError(r.stdout[-1300:])
    return r.stdout


def tests(name):
    run("iverilog","-g2012","-Wall","-s",name,"-o","test",*src,name+".sv")
    out=run("vvp","test")
    ends=[x for x in out.splitlines() if x.startswith("PASS ")]
    require(len(ends)==1,"no result")
    print(name,ends[0],flush=True)
    return out,[int(x) for x in ends[0].split()[1:]]


def safety():
    # Use the clocked implementation. A deployment must separately qualify
    # asynchronous reset and ensure the storage contract holds.
    setup="read_verilog -sv "+" ".join(src)+" turn_bound.sv; prep -top turn_bound -flatten; "+\
          "memory_map; async2sync; opt; check -assert; sat -seq "+str(BOUND)+" -set-at 1 reset_n 0 "
    proof=run("yosys","-Q","-p",setup+"-verify -prove bad 0")
    require("no model found: SUCCESS!" in proof,"safety check failed")
    size=re.search(r"Solving problem with (\d+) variables and (\d+) clauses",proof)
    outcome=run("yosys","-Q","-p",setup+"-falsify -prove display 0")
    require("model found: FAIL!" in outcome,"missing positive witness")
    print("PASS",BOUND,"sample safety bound and a reachable display",flush=True)
    return dict(samples=BOUND,violation=False,display_reachable=True,
                variables=int(size[1]),clauses=int(size[2]))


def decode(output):
    steps=[[],[]];cuts=[[],[]]
    for line in output.splitlines():
        if line.startswith(("STEP ","CUT ")):
            t,*items=line.split()
            kind,k,*fields=map(int,items)
            route=(steps if t=="STEP" else cuts)[kind]
            require(k==len(route),"skipped position")
            if t=="STEP":
                phase,q,credit,live,asks,hits,writes=fields
                require(q==0x1420+2*(k>=2) and writes==int(k>=2),"commit")
                require(credit==live==int(4<=k<18),"live period")
                require(asks==int(kind and k>=18) and hits==int(kind and k>=21),"effect")
            else:
                saved,before,after,renewed=fields
                require(saved==0x1420+2*(k>=2) and before==after==int(kind and k>=21)
                        and renewed==after+1,"cut consequences")
            route.append(fields)
    require(all(len(a)==25 for a in steps+cuts),"coverage")
    return steps,cuts


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="turn-check-") as folder:
        tmp=Path(folder)
        for f in COMMON+["turn_tb.sv","prior_tb.sv","word_tb.sv","turn_bound.sv"]:
            shutil.copyfile(HERE/f,tmp/Path(f).name)
        src=[Path(p).name for p in COMMON]
        print(run("iverilog","-V").splitlines()[0],run("yosys","-V").strip())
        output,counts=tests("turn_tb")
        prior=tests("prior_tb")[1]
        words=tests("word_tb")[1]
        require(prior==[1] and words==[65536,31*15],"negative control or eligibility")
        require(counts==[2*15*2*25,4*(14*25+2),4*14*21,21*14,21,17],"coverage")
        steps,cuts=decode(output)
        guard=safety()
        data=dict(steps=steps,cuts=cuts,counts=counts,prior=prior[0],words=words,guard=guard)
        if len(sys.argv)==2:
            with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(data,f,indent=1)
