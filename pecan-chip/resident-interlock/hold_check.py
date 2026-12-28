"""Clock-aware verification with explicit interruptions between samples."""
from hold_root import HERE,ROOT,setup,execute,pins,save,need,change,sha
from pathlib import Path
import tempfile,sys,re
TASKS=[("hold",0,True),("hold",1,True),("dated",2,False),("retry",2,False),("hold",4,False),("hold",3,False)]
def run(d,out,files,key,t,prove):
    name=key+str(t)
    (d/"proof.sv").write_text(change((HERE/"hold_proof.sv").read_text(),"PRIMARY_review",key+"_review"))
    ys=f"""read_verilog -sv -formal {' '.join(files)} proof.sv
chparam -set TEST {t} hold_proof
hierarchy -top hold_proof
proc; flatten; opt; check -assert
clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trace.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    check="pdr -T 40" if prove else "bmc3 -F 194 -T 35"
    cmd=f"read_aiger trace.aig; print_stats; {check}; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",cmd,timeout=52)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/(name+".txt")).write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(name,log[-640:]))
    else:
        match=re.search(r"asserted in frame (\d+)",log)
        need(match and "Status = 0" in log,(name,log[-580:]))
        frame=int(match[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,script=ys,engine=cmd,frame=frame,aiger=sha(d/"trace.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="contact-proof-") as wd:
        d=Path(wd);files=setup(d)
        checks=[run(d,out,files,*a) for a in TASKS]
        save(out/"proof.json",dict(inputs=pins(d,files),monitor=sha(HERE/"hold_proof.sv"),
             abc=sha(d/"usr/bin/berkeley-abc"),checks=checks))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
