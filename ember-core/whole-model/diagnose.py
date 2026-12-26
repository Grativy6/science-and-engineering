"""Bounded standalone tests for the finite sampler and design elaboration."""
import json
from tempfile import TemporaryDirectory
import subprocess as sp
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
V=480


def need(ok,description):
    if not ok:raise ArithmeticError(description)


def pick(y,draw,lut):
    # Same Q24 input and Q48 probabilities as the clocked sampler.
    order=np.argsort(-y,kind="stable")
    q=[int(float(x)*2**24) for x in y[order]]
    acc=[]
    total=0
    for s in q:
        n,f=divmod(q[0]-s,4096)
        if n<131072:
            u,v=int(lut[n]),int(lut[n+1])
            total+=u-((u-v)*f+2048)//4096
        acc.append(total)
    kept=next(i+1 for i,x in enumerate(acc) if x*25>=24*total)
    idx=next(i for i,x in enumerate(acc[:kept]) if (x<<32)>draw*acc[kept-1])
    return int(order[idx]),int(order[0]),kept,draw


def rng(state):
    state^=(state<<13)&0xffffffff
    state^=state>>17
    state^=(state<<5)&0xffffffff
    return state


def tool(*args):
    r=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=130)
    if r.returncode: raise RuntimeError(r.stdout[-1000:])
    return r.stdout


def examples():
    yield 1224,np.zeros(V,dtype=np.float32)
    y=np.full(V,-45,dtype=np.float32)
    y[-1]=10
    yield 0,y.copy()
    y[0]=10;y[13]=10
    for seed in (1,1224,1234567,2000973):
        yield seed,y.copy()
    for i in range(8):
        z=np.full(V,-60,dtype=np.float32)
        z[:4]=[0,-2.47888+i*.00001,-32,-40]
        yield 2000973,z
    z=np.linspace(-30,0,V,dtype=np.float32)
    for seed in [1,2015,2000973]:
        yield seed,z.copy()


if __name__=="__main__":
    with TemporaryDirectory(prefix="ember-picker-") as folder:
        tmp=Path(folder)
        for f in (HERE/"piece_picker.sv",HERE/"whole_ember.sv",HERE/"picker_tb.sv",
                HERE.parent/"ember_core.sv",HERE.parent/"math_unit.sv",
                HERE.parent/"first-layer/row_math.sv"):
            (tmp/f.name).write_bytes(f.read_bytes())
        lut=np.rint((1<<48)*np.exp(-np.arange(131073,dtype=np.float64)/(4096*.78))).astype(np.uint64)
        (tmp/"exp.mem").write_text("".join(f"{v:x}\n" for v in lut),encoding="ascii")
        cases=list(examples());nonbest=0
        with (tmp/"tests.txt").open("w") as f:
            print(len(cases),file=f)
            for seed,y in cases:
                idx,top,kept,draw=pick(y,rng(seed or 1),lut)
                nonbest+=int(idx!=top)
                if not y.any():need(top==0 and kept==461,"equal scores")
                print(f"{seed:x} {idx} {top} {kept} {draw:x}",file=f)
                for x in y.view("u4"):print(f"{x:x}",file=f)
        need(nonbest>0,"unused sampler")
        tool("iverilog","-g2012","-Wall","-s","picker_tb","-o","sim","piece_picker.sv","picker_tb.sv")
        print(tool("vvp","sim").splitlines()[0],"non-leading draws",nonbest,flush=True)
        # Leave memories as memory cells. A mapped gate count would depend
        # on a real SRAM implementation and the many read/write ports.
        print(tool("yosys","-V").strip())
        tool("yosys","-Q","-p","read_verilog -sv math_unit.sv ember_core.sv row_math.sv piece_picker.sv whole_ember.sv; hierarchy -check -top whole_ember; proc; flatten; opt; memory -nomap; opt; check -assert; write_json check.json")
        net=json.loads((tmp/"check.json").read_text())["modules"]["whole_ember"]
        print("PASS optimized RTL consistency, unplaced, memory mapping deferred.")
        for name,cell in net["cells"].items():
            if cell["type"].startswith("$mem"):
                p=cell["parameters"]
                print("Memory",name,int(p["SIZE"],2),"words x",int(p["WIDTH"],2),"bits")
