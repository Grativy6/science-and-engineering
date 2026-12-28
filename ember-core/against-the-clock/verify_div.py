"""Compare the divider lowering with integer truncation at every width in the coarse designs."""
from pathlib import Path
import random,json,tempfile,subprocess as sp,sys
HERE=Path(__file__).resolve().parent

def shapes(root):
    counts={}
    for d in sorted(root.glob("*-plain/coarse.json")):
        cells=json.loads(d.read_bytes())["modules"]["first_light"]["cells"]
        for c in cells.values():
            if c["type"] not in ("$div","$mod"):continue
            a,b,y,sa,sb=[int(c["parameters"][k],2) for k in ("A_WIDTH","B_WIDTH","Y_WIDTH","A_SIGNED","B_SIGNED")]
            assert sa==sb and max(a,b,y)<=32
            key=c["type"],a,b,y,sa
            counts[key]=counts.get(key,0)+1
    return sorted(counts)

def sample(v,n,s):
    v&=(1<<n)-1
    return v-(1<<n) if s and (v>>(n-1)) else v

def check(spec):
    lines=["module \\test","  wire width 32 input 1 \\a","  wire width 32 input 2 \\b"]
    outputs=[]
    for j,(op,a,b,y,s) in enumerate(spec):
        name="y"+str(j);outputs.append(name)
        lines.extend([f"  wire width {y} output {j+3} \\{name}",f"  cell {op} \\op{j}"])
        for k,v in zip(["A_WIDTH","B_WIDTH","Y_WIDTH","A_SIGNED","B_SIGNED"],(a,b,y,s,s)):
            lines.append(f"    parameter \\{k} {v}")
        lines.extend([f"    connect \\A \\a [{a-1}:0]",f"    connect \\B \\b [{b-1}:0]",f"    connect \\Y \\{name}","  end"])
    lines.extend(["end",""])
    rng=random.Random(512)
    edges=sorted({0,1,2,3,4,5,6,7,9,31,1023,0x55555555,0xaaaaaaaa,*((2**i+j)&0xffffffff for i in [3,7,8,9,15,16,31,32] for j in range(-2,3))})
    samples=[(x,y) for x in edges for y in edges if y]+[(rng.getrandbits(32),rng.getrandbits(32)) for _ in range(4096)]
    tests=0
    tb=["module tb; reg [31:0] a,b; integer i,n;"]
    for j,(_,a,b,y,s) in enumerate(spec):tb.append(f"wire [{y-1}:0] y{j};")
    tb+=["test u(a,b,"+",".join(outputs)+");","initial begin","n=$fopen(\"vectors\",\"r\");",
         f"for(i=0;i<{len(samples)};i=i+1) begin",
         'if($fscanf(n,"%h %h",a,b)!=2) $fatal(1); #1;',
         '$display("'+" ".join(["%h"]*len(outputs))+'",'+",".join(outputs)+");",
         "end end endmodule"]
    with tempfile.TemporaryDirectory(prefix="div-test-") as d:
        p=Path(d)
        (p/"test.il").write_text("\n".join(lines));(p/"tb.v").write_text("\n".join(tb))
        (p/"vectors").write_text("".join(f"{x:x} {y:x}\n" for x,y in samples))
        sp.run(["yosys","-q","-p",f"read_rtlil test.il; techmap -map {HERE}/arithmetic.v; opt; check -assert; write_verilog -noattr lowered.v"],cwd=d,check=True)
        sp.run(["iverilog","-g2012","-o","test","lowered.v","tb.v"],cwd=d,check=True)
        data=sp.check_output(["vvp","test"],cwd=d,text=True).splitlines()
        for (xx,yy),ls in zip(samples,data,strict=True):
            for (op,a,b,w,s),v in zip(spec,ls.split(),strict=True):
                x,y=sample(xx,a,s),sample(yy,b,s)
                if y==0:continue
                q=abs(x)//abs(y)*(-1 if (x<0)!=(y<0) else 1)
                expected=(q if op=="$div" else x-q*y)&((1<<w)-1)
                if int(v,16)!=expected:raise RuntimeError((op,a,b,w,s,x,y,expected,v))
                tests+=1
    return dict(shapes=spec,inputs=len(samples),tests=tests,seed=512)

if __name__=="__main__":
    spec=shapes(Path(sys.argv[1]))
    result=check(spec)
    print("PASS",len(spec),"types",result["tests"],"nonzero divisor comparisons")
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open("x") as f:json.dump(result,f,indent=2)
