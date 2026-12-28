"""Four-instant chronology, matched private map and cue provenance."""
import tempfile,sys,re
from pathlib import Path
from job_root import HERE,NAMES,execute,setup,save,need,pins,sha
def tasks():
    yield (0,0,0,True)
    yield (0,1,0,True)
    for mode in range(1,6):yield mode,2,0,False
    for i in range(6):yield 0,3,i,False
def run(d,files,out,mode,t,lane,prove):
    name=f"{NAMES[mode]}-{t}-{lane}"
    ys=f"""read_verilog -sv -formal {' '.join(files)}
chparam -set MODE {mode} -set TEST {t} -set LANE {lane} job_proof
hierarchy -top job_proof
proc; flatten; opt; check -assert
clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols net.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    check="pdr -T 45" if prove else "bmc3 -F 134 -T 30"
    engine=f"read_aiger net.aig; print_stats; {check}; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=53)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/(name+".txt")).write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(name,log[-580:]))
    else:
        match=re.search(r"asserted in frame (\d+)",log)
        need(match and "Status = 0" in log,(name,log[-410:]))
        frame=int(match[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,ys=ys,engine=engine,aiger=sha(d/"net.aig"),frame=frame)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="job-proof-") as wd:
        d=Path(wd);files=setup(d,[HERE/"job_proof.sv"])+["job_proof.sv"]
        rows=[run(d,files,out,*a) for a in tasks()]
        save(out/"proof.json",dict(inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc"),checks=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
