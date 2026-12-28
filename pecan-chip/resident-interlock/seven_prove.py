"""Prove origin, one use and retrospective attribution under adjacent errors."""
from seven_root import *
from ink_prove import model as previous
import re
TASKS=[(0,False,True),(1,False,False),(2,False,False),(4,False,False),(5,False,False),
       (6,False,False),(7,True,False),(3,False,False)]
def model():
    s=previous()
    s=s[:s.index("    localparam [W-1:0] A=")]+text(HERE/"seven_watch.svh")
    s=change(s,"parameter integer W=5,FAULT=0,TEST=0,ROLLBACK=0,NO_GAP=0","parameter integer W=7,FAULT=0,TEST=0,ROLLBACK=0,NO_GAP=1")
    s=change(s,"input wire flip,","input wire [2:0] observer_index,input wire flip,")
    return s
def check(d,out,files,t,control,prove):
    key=f"case{t}"
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set TEST {t} -set ROLLBACK {int(t==3)} ink_proof
hierarchy -top ink_proof
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger trial.aig; print_stats; "+("pdr -T 99" if prove else "bmc3 -F 112 -T 48")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=110)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/(key+".txt")).write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(key,log[-620:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(key,log[-620:]))
        frame=int(m[1])
    print(key,"proved" if prove else f"witness {frame}",flush=True)
    return dict(test=t,common_first=control,frame=frame,aiger=sha(d/"trial.aig"),ys=ys,engine=engine)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="named-bank-") as temp:
        d=Path(temp);prepare(d,[]);files=assemble(d)+["audit.sv"]
        (d/"audit.sv").write_text(model())
        (out/"audit.sv").write_text(model())
        record=pins(d,files);results=[]
        for case,variant_id,prove in TASKS:
            (d/"seven_storage.sv").write_text(variant(variant_id))
            results.append(check(d,out,files,case,variant_id,prove))
        save(out/"proof.json",dict(inputs=record,control=hashlib.sha256(variant(True).encode()).hexdigest(),
            abc=sha(d/"usr/bin/berkeley-abc"),checks=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
