"""Fresh arithmetic and synthesis checks for the extended layer engine."""
from pathlib import Path
import sys,itertools,subprocess as sp,tempfile,json,struct,math
from fractions import Fraction as F
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from reference import value, rounded, need


def run(*args):
    r=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=150)
    if r.returncode:raise RuntimeError(r.stdout[-1250:])
    return r.stdout


def word(f):
    return struct.unpack("<I",struct.pack("<f",f))[0]


def table():
    a=np.arange(131073,dtype=np.float64)
    return np.rint((1<<48)/(np.exp(a/4096)+1)).astype(np.uint64)


def check():
    # Directed tests, including cancellation, ties, mantissa carry and wide gaps.
    cases=[0,0x80000000,word(1.),word(-1.),0x3f800001,0x3f800002,0x3f7fffff,
           word(2**-12),word(-2**-12),word(2**-34),word(2**-24),word(2**-25),
           word(2**-51),word(-2**-54),word(2**9),word(2**25),word(-2**38)]
    with (tmp/"mac.txt").open("w") as out:
        for a,b,c in itertools.product(cases,repeat=3):
            ref=rounded(value(a)*value(b)+value(c))
            print(f"{a:x} {b:x} {c:x} {ref:x} 0",file=out)
        for s in (1,0x80000001,0x7f800000,0x7fc00011):
            for k in range(3):
                abc=[word(1.)]*3;abc[k]=s
                print(*(f"{a:x}" for a in abc),"0 1",file=out)
        print("7f7fffff 7f7fffff 0 0 1",file=out)
        print("00800000 00800000 0 0 1",file=out)
    lut=table()
    worst=[0.,0.]
    with (tmp/"curve.txt").open("w") as out:
        for h in (0,1):
            for x in [i/113 for i in range(-4100,4101)]+[2**-i for i in range(1,50)]:
                arg=word(x);v=value(arg)
                t=int(abs(v)*(1<<(40+h)))
                addr=min(131072,t>>28)
                u,z=[int(lut[min(131072,addr+i)]) for i in (0,1)]
                q=0 if addr==131072 else u-round_down_at_half((u-z)*(t%(1<<28)))
                exact=F(q,1<<48)
                y=(1-2*exact)*(-1 if v<0 else 1) if h else (exact if v<0 else 1-exact)
                bits=rounded(y)
                print(f"{arg:x} {h} {addr} {u:x} {z:x} {bits:x}",file=out)
                target=math.tanh(float(v)) if h else 1/(1+math.exp(-float(v)))
                worst[h]=max(worst[h],abs(float(value(bits))-target))
    print("Worst sampled errors (sigmoid, tanh)",worst,flush=True)
    need(max(worst)<4e-8,"sampled error")


def round_down_at_half(n):
    # Round the subtracted delta upward on a half, hence the tail downward.
    return (n+2**27)//2**28


with tempfile.TemporaryDirectory(prefix="layer-arithmetic-") as td:
    tmp=Path(td)
    for f in (HERE/"row_math.sv",HERE/"first_layer.sv",HERE/"bench.sv",
              HERE.parent/"math_unit.sv",HERE.parent/"ember_core.sv"):
        (tmp/f.name).write_bytes(f.read_bytes())
    check()
    for top in ("check_mac","check_curve"):
        run("iverilog","-g2012","-Wall","-s",top,"-o","sim","row_math.sv","bench.sv")
        print(run("vvp","sim").splitlines()[0],flush=True)
    print(run("yosys","-V").strip(),flush=True)
    run("yosys","-Q","-p","read_verilog -sv math_unit.sv ember_core.sv row_math.sv first_layer.sv; synth -top first_layer -flatten -noabc; check -assert; write_json net.json")
    cells=json.loads((tmp/"net.json").read_text())["modules"]["first_layer"]["cells"]
    print(len(cells),"generic cells,",sum("DFF" in c["type"] for c in cells.values()),"flip-flops included; external memories excluded.")
