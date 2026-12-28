"""Check the raw transition witness and full reference equivalence."""
from bell_root import *
from echo_build import prepare
import re,sys
TASKS=[(0,0,True),(0,1,True),(0,3,False),(0,4,False)]+[(m,2,False) for m in range(2,7)]
def run(d,files,out,mode,t,prove):
    name=NAMES[mode]+str(t)
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set MODE {mode} -set TEST {t} bell_proof
hierarchy -top bell_proof
proc; flatten; opt; memory; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols gate.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger gate.aig; print_stats; "+("pdr -T 55" if prove else "bmc3 -F 66 -T 28")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=72)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{name}.txt").write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(name,log[-430:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(name,log[-430:]))
        frame=int(m[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,aiger=sha(d/"gate.aig"),ys=ys,engine=engine)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="bell-pdr-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["proof.sv"]
        (d/"proof.sv").write_bytes((HERE/"bell_proof.sv").read_bytes())
        checks=[run(d,files,out,*t) for t in TASKS]
        save(out/"proof.json",dict(inputs=pins(d,files),checks=checks,abc=sha(d/"usr/bin/berkeley-abc")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
