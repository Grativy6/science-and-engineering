"""Check the integrated controller and reach the damaged variants."""
from pathlib import Path
from writer_root import HERE,ROOT,setup,execute,need,save,pins,sha
import tempfile,sys,re
TASKS=[(0,0,True),(0,1,True),(1,2,False),(2,3,False),(3,4,False),(0,5,False),(0,6,False)]
def run(d,files,out,mode,t,prove):
    name=f"port{mode}-t{t}"
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set CONTROL {mode} -set TEST {t} writer_proof
hierarchy -top writer_proof
proc; flatten; opt; memory; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols panel.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger panel.aig; print_stats; "+("pdr -T 65" if prove else "bmc3 -F 80 -T 38")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=77)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{name}.txt").write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(name,log[-480:]))
    else:
        m=re.search(r"asserted in frame (\d+)",log)
        need(m and "Status = 0" in log,(name,log[-460:]))
        frame=int(m[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,aiger=sha(d/"panel.aig"),ys=ys,engine=engine)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="port-formal-") as wd:
        d=Path(wd);files=setup(d,[HERE/"writer_proof.sv"])+["writer_proof.sv"]
        rows=[run(d,files,out,*task) for task in TASKS]
        save(out/"proof.json",dict(inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc"),checks=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
