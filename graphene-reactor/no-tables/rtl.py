"""Replay SystemVerilog with installed Icarus Verilog, vvp and Yosys."""
from pathlib import Path
import sys, subprocess as sp, tempfile, json

base=Path(__file__).resolve().parent
rtl=base/"five_bit.sv"
sys.path.insert(0,str(rtl.parent))
from check_arithmetic import rows31

def run(*args):
    r=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=45)
    if r.returncode:
        raise RuntimeError(r.stdout[-1200:])
    return r.stdout


with tempfile.TemporaryDirectory(prefix="counter-") as temp:
    tmp=Path(temp)
    iv,vvp,ys=["iverilog"],["vvp"],["yosys"]
    print(run(*iv,"-V").splitlines()[0],run(*ys,"-V").strip())
    print(run(*iv,"-g2012","-Wall","-s","five_bit","-tnull",rtl).strip())
    rows=list(rows31())
    if len(rows)!=31:
        raise AssertionError("range count")
    (tmp/"ranges.txt").write_text("".join(f"{x} {y}\n" for x,y in rows))
    run(*iv,"-g2012","-Wall","-s","fixture","-o","sim",rtl,base/"interface.sv")
    print(run(*vvp,"sim").splitlines()[0])
    # Independent behavior spec in a test-only module, outside synthesis.
    miter=["module miter(input [21:0] i,input [4:0] s,output fail);",
           "wire [4:0] h; wire [22:0] cut; tick_arithmetic dut(i,s,h,cut);",
           "reg [4:0] e; reg [22:0] c;",
           "always @* begin e=0; c=23'h7fffff;"]
    for index,(start,threshold) in enumerate(rows):
        if index:
            miter.append(f"if(i>=22'd{start}) e=5'd{index};")
        miter.append(f"if(s==5'd{index}) c=23'd{threshold};")
    miter.extend(["end","assign fail=(e!=h)||(c!=cut);","endmodule"])
    (tmp/"ref.v").write_text("\n".join(miter))
    (tmp/"target.sv").write_bytes(rtl.read_bytes())
    proof=run(*ys,"-Q","-p","read_verilog -sv target.sv ref.v; hierarchy -top miter; proc; flatten; opt; memory_map; opt; sat -verify -prove fail 0")
    if "SUCCESS" not in proof:
        raise ArithmeticError(proof[-400:])
    print("PASS Yosys SAT equivalence to independent 31-row specification for all 22-bit first inputs and 5-bit states.")
    # Inspect inference before mapping; then separately count generic flip-flops.
    run(*ys,"-Q","-p","read_verilog -sv target.sv; hierarchy -check -top five_bit; proc; flatten; opt; check -assert; write_json generic.json; synth -top five_bit -noabc; check -assert; write_json gates.json")
    def cells(f):
        design=json.loads((tmp/f).read_text())["modules"]["five_bit"]
        if design.get("memories"):
            raise ArithmeticError("memory array present")
        return list(design["cells"].values())
    coarse=cells("generic.json")
    from collections import Counter
    mapped=Counter(x["type"] for x in cells("gates.json"))
    print("Pre-mapping",dict(Counter(x["type"] for x in coarse)))
    print("Generic primitives",dict(mapped))
    registers=[x for x in coarse if "dff" in x["type"].lower()]
    if (len(registers)!=1 or len(registers[0]["connections"]["Q"])!=5 or
        any(t in cell["type"].lower() for cell in coarse for t in ("mem","latch","rom")) or
        any(t in k.lower() for k in mapped for t in ("mem","latch","rom")) or
        sum(n for k,n in mapped.items() if "DFF" in k)!=5):
        raise ArithmeticError("unexpected state or array")
    print("PASS 5 flip-flops, no memory arrays, inferred ROMs or latches in this generic build.")

    # Observe the cost of a constant ID while leaving all output bits visible.
    text=(rtl.parent/"tagged_ticks.sv").read_text()
    (tmp/"tag.sv").write_text(text)
    run(*iv,"-g2012","-Wall","-s","tag_fixture","-o","tags","target.sv","tag.sv",base/"tags.sv")
    print(run(*vvp,"tags").splitlines()[0])
    prev=None
    for width,tag in [(1,1),(4,9),(8,0x96),(16,0xab32),(32,0x3a5e005a)]:
        run(*ys,"-Q","-p",
            "read_verilog -sv target.sv tag.sv; "
            f"chparam -set SOURCE_BITS {width} -set SOURCE {tag} tagged_ticks; "
            "synth -flatten -top tagged_ticks -noabc; check -assert; write_json labeled.json")
        doc=json.loads((tmp/"labeled.json").read_text())["modules"]["tagged_ticks"]
        count=Counter(x["type"] for x in doc["cells"].values())
        wires=doc["ports"]["receipt"]["bits"]
        if (len(wires)!=width+2 or wires[2:]!=list(f"{tag:0{width}b}"[::-1]) or
            any(not isinstance(bit,int) for bit in wires[:2]) or
            sum(n for gate,n in count.items() if "DFF" in gate)!=6 or
            any(t in gate.lower() for gate in count for t in ("mem","latch","rom"))):
            raise ArithmeticError((width,wires,count))
        if prev is None:
            print("Tagged primitives",dict(count))
        print(f"PASS {width} fixed source bits, {len(wires)} payload wires, 6 flip-flops, {sum(count.values())} generic cells")
        if prev is not None and count!=prev:
            print("Primitive mix changed",dict(count))
        prev=count
