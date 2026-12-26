"""Run the programmable core with the public synthetic row."""
from pathlib import Path
from tempfile import TemporaryDirectory
import itertools,subprocess as sp,json
from reference import HERE,need,program,run,trace,value,rounded,N


def tool(*args):
    r=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=100)
    if r.returncode:raise RuntimeError(r.stdout[-1400:])
    return r.stdout


def vectors():
    f=[0,0x80000000,0x37800000,0x39800000,0x3f7fffff,0x3f800000,0x3f800001,
       0x3f800002,0xbf800000,0xbf800001,0x42ffffff,0xc2ffffff]
    for op in range(3):
        for a,b,c in itertools.product(f,f,f if op==2 else [0]):
            x,y,z=map(value,(a,b,c))
            out=rounded((x*y,x+y,x*y+z)[op])
            yield op,a,b,c,out,0
    for bad in (1,0x37000000,0x43000000,0x7f800000,0x7fc00000):
        for k in range(3):
            args=[0,0,0];args[k]=bad
            yield 2,*args,0,1
    yield 3,0,0,0,0,1


def save(name,items,width,length):
    need(len(items)<=length,"space")
    (tmp/name).write_text("".join(f"{v:0{width}x}\n" for v in items+[0]*(length-len(items))),encoding="ascii")


if __name__=="__main__":
    pairs,_=run()
    with TemporaryDirectory(prefix="ember-row-") as td:
        tmp=Path(td)
        for f in ("ember_core.sv","math_unit.sv","bench.sv"):
            (tmp/f).write_bytes((HERE/f).read_bytes())
        print(tool("iverilog","-V").splitlines()[0],tool("yosys","-V").strip())
        with (tmp/"alu.txt").open("w") as output:
            for op,a,b,c,x,flag in vectors():
                print(op,f"{a:x} {b:x} {c:x} {x:x}",flag,file=output)
        for top in ("math_tb","core_tb"):
            tool("iverilog","-Wall","-g2012","-s",top,"-o","sim","math_unit.sv","ember_core.sv","bench.sv")
            if top=="math_tb":print(tool("vvp","sim").splitlines()[0],flush=True)
        for n,rev,fused in itertools.product((8,N),range(2),range(2)):
            inputs=pairs[:n][::-1] if rev else pairs[:n]
            steps=trace(inputs)
            save("rom.mem",program(n,fused),4,256)
            save("data.mem",[p[k] for k in (0,1) for p in inputs],8,512)
            save("expected.mem",[t[1+fused] for t in steps],8,N)
            save("mul.mem",[t[0] for t in steps],8,N)
            print(tool("vvp","sim",f"+N={n}",f"+FUSED={fused}",f"+REV={rev}").splitlines()[0],flush=True)
        tool("yosys","-Q","-p","read_verilog -sv math_unit.sv ember_core.sv; synth -top ember_core -flatten -noabc; check -assert; write_json cells.json")
        cells=json.loads((tmp/"cells.json").read_text())["modules"]["ember_core"]["cells"]
        print(len(cells),"generic cells including",sum("DFF" in c["type"] for c in cells.values()),"temporary flip-flops")
