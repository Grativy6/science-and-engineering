"""Clocked name, challenge and acceptance checks on verified return fields."""
from lampname_root import *
import re
TESTS=(("audit",6),("tags",1))
def check(d,out,f,t):
    top="lampname_"+f;name=f+"-"+str(t)
    ys=f"""read_verilog -formal -sv gleam_receipt.sv lampname.sv lampname_monitor.sv
chparam -set TEST {t} {top}
hierarchy -top {top}
proc -norom; flatten; opt; check -assert; async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols gate.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    cmd="read_aiger gate.aig; print_stats; "+("pdr -T 49" if not t else "bmc3 -F 63 -T 26")+"; print_status"
    log=re.sub(r'\x1b\[[0-9;]*m','',execute(d,"./usr/bin/berkeley-abc","-c",cmd,timeout=68))
    (out/(name+".txt")).write_text(log)
    frame=None
    if not t:need("Property proved" in log and "Status = 1" in log,(name,log[-280:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(name,log[-280:]))
        frame=int(m[1])
    print(name,"proved" if not t else f"witness {frame}",flush=True)
    return dict(name=name,script=ys,proof=cmd,frame=frame,aig=sha(d/"gate.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="receipt-check-") as tmp:
        d=Path(tmp);prepare(d,[])
        fs=["gleam_receipt.sv","lampname.sv","lampname_monitor.sv"]
        for f in fs:(d/f).write_bytes((HERE/f).read_bytes())
        checks=[check(d,out,f,t) for f,n in TESTS for t in range(n+1)]
        save(out/"proof.json",dict(inputs=pins(d,fs),abc=sha(d/"usr/bin/berkeley-abc"),checks=checks))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
