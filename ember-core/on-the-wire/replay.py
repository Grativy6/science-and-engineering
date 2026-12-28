"""Replay the final structural Verilog by the existing bit-parallel harness."""
from pathlib import Path
import importlib.util,sys,tempfile,json,re,os
HERE=Path(__file__).resolve().parent
FIXTURES=HERE.parent/"both-ends/replays.json"
def run(root,b,r):
    d=root/f"{b}x{r}-plain"
    path=HERE.parent/("both-ends" if r==8 else "against-the-clock")/"logic.py"
    spec=importlib.util.spec_from_file_location("mapped_check",path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with tempfile.TemporaryDirectory(dir=root,prefix="trace-") as wd:
        p=Path(wd);out=p/d.name;out.mkdir()
        mod.REC=p
        data=json.loads(FIXTURES.read_bytes())["bench" if r==8 else "lower"]
        (p/("replays.json" if r==8 else "results.json")).write_text(json.dumps({"bench":data}))
        (p/"cells.lib").hardlink_to(root/"cells.lib")
        source=(d/"physical_out.v").read_text()
        # Tie cells are fixed literals. No functional output on a CTS load.
        counts=dict(cells=0,loads=0,ties=0)
        with (out/"margin.v").open("w") as fp:
            fp.write("  assign decoded = accepted;\n  assign failed = refused;\n")
            if "assign decoded = accepted;" not in source or "assign failed = refused;" not in source:
                raise ValueError("output alias")
            for decl in re.findall(r"(?m)^ (input [^;]+;)",source):fp.write("  "+decl+"\n")
            for m in re.finditer(r'(?m)^ (\w+_X\d+)\s+(\S+) \(([^;]+)\);',source):
                kind,inst,pins=m.groups()
                counts["cells"]+=1
                if inst.startswith("clkload") and re.fullmatch(r"\.A\([^)]+\)",pins):
                    counts["loads"]+=1;continue
                if kind.startswith("LOGIC"):
                    if (kind,pins) not in (("LOGIC0_X1",".Z(section[3])"),("LOGIC1_X1",".Z(pnr_one)")):
                        raise ValueError(("unexpected constant",m[0]))
                    counts["ties"]+=1;continue
                pins=pins.replace("(pnr_one)","(1'b1)").replace("(section[3])","(1'b0)")
                fp.write(f"  {kind} c{counts['cells']} ({pins});\n")
        actual=int(re.search(r'(?m)^CELLS (\d+)',(d/"extract.log").read_text())[1])
        if counts["cells"]!=actual or counts["ties"]!=2:raise ValueError((counts,actual))
        (out/"margin.rpt").write_text("CELLS "+str(actual-counts["loads"]-2)+"\n")
        mod.replay(p,b,r)
        result=json.loads((out/"logic.json").read_bytes())
        counts['dummy_loads']=counts.pop('loads')
        result.update(counts)
        if result['loads']!=(59 if b==32 else 60):raise ValueError('case count')
        if result["mismatches"]:raise ValueError(result)
        (d/"replay.json").write_text(json.dumps(result,indent=1))
        print("PASS",result)
if __name__=="__main__":run(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
