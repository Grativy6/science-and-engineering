"""Regenerate the exact buffered timing netlist, then prepare known constant ties for physical placement."""
import hashlib,sys,json,shutil,re,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
def digest(f):
    with f.open("rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()
import fanout,hold,margin
def check(b,s):
    if not b:raise RuntimeError(s)
def build(root,b,r):
    old=HERE.parent/("both-ends" if r==8 else "photo-finish")/"runs"/f"{b}x{r}"
    d=root/f"{b}x{r}-plain"
    info=json.loads((old/"measurements.json").read_bytes())["netlist"]
    check(digest(d/"direct.v")==info["direct.v"]["sha256"],"mapping mismatch")
    if (d/"matched.json").exists():
        prior=json.loads((d/"matched.json").read_bytes())
        check(digest(d/"physical.v")==prior["physical"] and digest(d/"margin.v")==info["margin.v"]["sha256"],"existing mapping")
        print("REUSED",b,r)
        return
    shutil.copyfile(old/"raw.rpt",d/"raw.rpt")
    fanout.build(root,b,r)
    hold.build(root,b,r)
    margin.build(root,b,r)
    for k in ("direct","tuned","buffered","margin"):
        check(digest(d/(k+".v"))==info[k+".v"]["sha256"],k)
    content=(d/"margin.v").read_text()
    check(content.count(".D(1'b1)")==1,"tie input")
    check(content.count("assign section[3] = 1'b0;")==1,"tie output")
    content=content.replace(".D(1'b1)",".D(pnr_one)").replace("assign section[3] = 1'b0;","LOGIC0_X1 pnr_tie_zero (.Z(section[3]));")
    content=content.replace("  wire ","  wire pnr_one;\n  wire ",1).replace("endmodule","  LOGIC1_X1 pnr_tie_one (.Z(pnr_one));\nendmodule")
    (d/"physical.v").write_text(content)
    s=(old/"margin.tcl").read_text()
    s=s[s.index("create_clock"):s.index("report_clock_properties")]
    # No wire-load assumption. Placement, routing or extraction supplies RC.
    s="".join(l for l in s.splitlines(keepends=True) if "set_wire_load_model" not in l)
    (d/"clock.sdc").write_text(s)
    (d/"matched.json").write_text(json.dumps(dict(bits=b,rate=r,sha256=info["margin.v"]["sha256"],physical=digest(d/"physical.v"),original=info["cells"],expected=info["cells"]+2),indent=1))
    print("MATCH",b,r,info["cells"])
if __name__=="__main__":build(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
