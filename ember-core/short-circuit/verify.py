"""Regenerate every source and check all divider shapes in the mapped experiments."""
from pathlib import Path
import json,sys,tempfile,random,subprocess
import narrow,quick,scaled,ranked
from narrow import quarter,need
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"against-the-clock"
sys.path.insert(0,str(BASE))
import prepare,verify_div

def simulate(spec):
    # A constant port is essential to exercise the reciprocal pilot.
    lines=["module \\test","  wire width 32 input 1 \\a"]
    for j,(op,a,b,y,s,d) in enumerate(spec):
        lines.extend([f"  wire width {y} output {j+2} \\y{j}",f"  cell {op} \\op{j}"])
        for key,v in zip(["A_WIDTH","B_WIDTH","Y_WIDTH","A_SIGNED","B_SIGNED"],(a,b,y,s,s)):
            lines.append(f"    parameter \\{key} {v}")
        lines.extend([f"    connect \\A \\a [{a-1}:0]",f"    connect \\B {b}'{d:0{b}b}",f"    connect \\Y \\y{j}","  end"])
    lines.extend(["end",""])
    rng=random.Random(512)
    samples=sorted({0,1,2,*((2**i+j)&0xffffffff for i in range(33) for j in range(-2,3)),
                    *(rng.getrandbits(32) for _ in range(1024))})
    tb=["module tb; reg [31:0] a; integer i,n;"]
    for j,(_,a,b,y,s,d) in enumerate(spec):tb.append(f"wire [{y-1}:0] y{j};")
    tb+=["test u(a,"+",".join(f"y{j}" for j in range(len(spec)))+");","initial begin",'n=$fopen("vectors","r");',
         f"for(i=0;i<{len(samples)};i=i+1) begin",
         'if($fscanf(n,"%h",a)!=1) $fatal(1); #1;',
         '$display("'+" ".join(["%h"]*len(spec))+'",'+",".join(f"y{j}" for j in range(len(spec)))+");",
         "end end endmodule"]
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)
        (p/"test.il").write_text("\n".join(lines));(p/"tb.v").write_text("\n".join(tb))
        (p/"vectors").write_text("".join(f"{x:x}\n" for x in samples))
        subprocess.run(["yosys","-q","-p",f"read_rtlil test.il; techmap -map {HERE}/arithmetic.v; opt; check -assert; write_verilog -noattr lowered.v"],cwd=p,check=True)
        subprocess.run(["iverilog","-g2012","-o","test","lowered.v","tb.v"],cwd=p,check=True)
        data=subprocess.check_output(["vvp","test"],cwd=p,text=True).splitlines()
        for xx,ls in zip(samples,data,strict=True):
            for (op,a,b,w,s,d),v in zip(spec,ls.split(),strict=True):
                x,y=verify_div.sample(xx,a,s),verify_div.sample(d,b,s)
                q=abs(x)//abs(y)*(-1 if (x<0)!=(y<0) else 1)
                expected=(q if op=="$div" else x-q*y)&((1<<w)-1)
                need(int(v,16)==expected,(op,a,b,w,s,x,y,expected,v))
    return dict(shapes=spec,inputs=len(samples),tests=len(spec)*len(samples),seed=512)

def check(parent):
    base=BASE
    ref=json.loads((base/"source-manifest.json").read_bytes())
    rows={};constants=set();all_shapes=set()
    for label,module in (("bench",None),("narrow",narrow),("quick",quick),("scaled",scaled),("ranked",ranked)):
        d=parent/label
        need(prepare.digest(d/"cells.lib")==prepare.PIN,label)
        for bits in (32,33):
            key=f"{bits}x2-plain"
            with tempfile.TemporaryDirectory() as scratch:
                src=Path(scratch)/"rtl"
                files=module.sources(bits,src) if module else quarter.sources(bits,src,2)
                actual=d/key/"src"
                hashes={f.name:prepare.digest(f) for f in sorted(actual.iterdir())}
                need(set(hashes)==set(ref[key]),"inventory")
                for f in src.iterdir():need(hashes[f.name]==prepare.digest(f),f.name)
                changed=sorted(k for k in hashes if hashes[k]!=ref[key][k])
                need(set(changed)<={"windows.sv","skip.sv","phase.sv","bundle.sv","gate.sv","prefix.sv","resolve.sv"},changed)
                if not module:
                    need(not changed,"pilot inputs")
                    cells=json.loads((d/key/"coarse.json").read_bytes())["modules"]["first_light"]["cells"]
                    for c in cells.values():
                        if c["type"] not in ("$div","$mod"):continue
                        if not all(v in ("0","1") for v in c["connections"]["B"]):continue
                        a,b,y,s=[int(c["parameters"][k],2) for k in ("A_WIDTH","B_WIDTH","Y_WIDTH","A_SIGNED")]
                        const=int("".join(reversed(c["connections"]["B"])),2)
                        if const:constants.add((c["type"],a,b,y,s,const))
                    del cells
                rows[label+str(bits)]=dict(files=hashes,changed=changed)
                print("PASS",label,bits,changed,flush=True)
            # The legacy helper limits outputs to 32 as well as inputs.
            # Nested expressions may be zero extended to 51 or 55 bits.
            cells=json.loads((d/key/"coarse.json").read_bytes())["modules"]["first_light"]["cells"]
            for c in cells.values():
                if c["type"] not in ("$div","$mod"):continue
                a,b,y,sa,sb=[int(c["parameters"][k],2) for k in ("A_WIDTH","B_WIDTH","Y_WIDTH","A_SIGNED","B_SIGNED")]
                need(sa==sb and max(a,b)<=32 and y<=64 and (y<=32 or not sa),"shape")
                all_shapes.add((c["type"],a,b,y,sa))
            del cells
    pilot=simulate(sorted(constants))
    common=verify_div.check(sorted(all_shapes))
    print("PASS",pilot["tests"],"constant pilot",common["tests"],"shared width checks")
    return dict(exports=rows,constants=pilot,common=common)

if __name__=="__main__":
    res=check(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:json.dump(res,f,indent=1)
