"""Sampled invariants and their falsification controls."""
from stamp_root import HERE,setup,execute,save,need,pins,sha
from pathlib import Path
import re,tempfile,sys
def run(d,files,out,k,m,t,i,prove):
    name=f"k{k}-m{m}-t{t}-{i}"
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set K {k} -set MODE {m} -set TEST {t} -set LANE {i} stamp_proof
hierarchy -top stamp_proof
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols model.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    cmd="read_aiger model.aig; print_stats; "+("pdr -T 27" if prove else "bmc3 -F 44 -T 24")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",cmd)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{name}.txt").write_text(log)
    frame=None
    if prove:need("Property proved" in log and "Status = 1" in log,(name,log[-530:]))
    else:
        w=re.search(r"asserted in frame (\d+)",log)
        need(w and "Status = 0" in log,(name,log[-530:]))
        frame=int(w[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,script=ys,engine=cmd,aiger=sha(d/"model.aig"))
def tasks():
    for k in (1,2):
        for t in (0,1):yield k,0,t,0,True
    for m in (1,2):
        yield 1,m,5,0,True
        yield 1,m,2,0,False
    yield 1,3,3,0,False
    for k in (1,2):
        for i in range(6):yield k,0,4,i,False
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="stamp-check-") as wd:
        d=Path(wd);files=setup(d,[HERE/"stamp_proof.sv"])+["stamp_proof.sv"]
        checks=[run(d,files,out,*params) for params in tasks()]
        save(out/"proof.json",dict(inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc"),checks=checks))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
