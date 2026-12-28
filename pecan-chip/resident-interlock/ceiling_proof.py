"""Temporal audit for the same seven-cell observer plus a wall-clock age."""
from ceiling_root import *
import seven_prove,re
TASKS=[(0,0,True),(0,1,True),(0,2,False),(0,3,False),(0,5,False),(2,4,False),(3,4,False),(4,6,False)]
def model():
    s=seven_prove.model()
    s=s[:s.index("    assign violation=")]+text(HERE/"ceiling_check.svh")
    s=change(s,"module ink_proof #(parameter integer W=7","module ceiling_proof #(parameter integer STYLE=0,W=7")
    s=change(s,"ink_top #(.W(W),.FAULT(FAULT)) dut(.*);","""wire expiry;
    wire [2:0] credit;wire [1:0] cost;
    timed_ink #(.STYLE(STYLE)) dut(.*);""")
    return change(s,"^(TEST==6?7'b0000010:0)","")
def run(d,out,files,style,test,prove):
    name=NAMES[style]+str(test)
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set STYLE {style} -set TEST {test} ceiling_proof
hierarchy -top ceiling_proof
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols time.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger time.aig; print_stats; "+("pdr -T 70" if prove else "bmc3 -F 84 -T 45")+"; print_status"
    s=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=82)
    s=re.sub(r'\x1b\[[0-9;]*m','',s)
    (out/(name+".txt")).write_text(s)
    frame=None
    if prove:need("Status = 1" in s and "Property proved" in s,(name,s[-490:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",s)
        need(m and "Status = 0" in s,(name,s[-430:]))
        frame=int(m[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,ys=ys,engine=engine,net=sha(d/"time.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="ceiling-pdr-") as tmp:
        d=Path(tmp);prepare(d,[]);files=assemble(d)+["proof.sv"]
        (d/"proof.sv").write_text(model());(out/"monitor.sv").write_text(model())
        rows=[run(d,out,files,*task) for task in TASKS]
        save(out/"audit.json",dict(inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc"),checks=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
