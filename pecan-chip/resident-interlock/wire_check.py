"""Check the interface at the actual return-link cut. No peripheral access."""
from pathlib import Path
import re,sys,tempfile,json,hashlib,shutil,itertools
from review_sources import HERE,BASE,prepare,tap,execute,sha,need,save
from echo_build import SHIFT
EXTRA=[HERE/"panel_link.sv",HERE/"return_wire.sv"]
WIDTH=[6,3,2,4,3]
LABEL=["raw","literal","relative","parity","onehot"]
def setup(d,extra):
    prepare(d,BASE+EXTRA+extra)
    return tap(d)+[f.name for f in EXTRA]
def proof(d,files,out,k,t,lane,want):
    label=f"{LABEL[k]}-{t}-{lane}"
    ys=f"""read_verilog -sv {' '.join(files)} wire_proof.sv
chparam -set KIND {k} -set TEST {t} -set LANE {lane} wire_proof
hierarchy -top wire_proof
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    check="pdr -T 32" if want else "bmc3 -F 46 -T 20"
    cmd=f"read_aiger trial.aig; print_stats; {check}; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",cmd)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{label}.txt").write_text(log)
    frame=None
    if want:need("Property proved" in log and "Status = 1" in log,(label,log[-700:]))
    else:
        m=re.search(r"asserted in frame (\d+)",log)
        need(m and "Status = 0" in log,(label,log[-700:]))
        frame=int(m[1])
    print(label,"proved" if want else f"witness {frame}",flush=True)
    return dict(code=k,test=t,lane=lane,script=ys,engine=cmd,aiger=sha(d/"trial.aig"),frame=frame)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="feedback-proof-") as wd:
        d=Path(wd)
        files=setup(d,[HERE/"wire_proof.sv"])
        record=dict(inputs={f.name:sha(f) for f in BASE+EXTRA+[HERE/"wire_proof.sv",HERE/"roles.sv",HERE/"review_sources.py"]},
            abc=sha(d/"usr/bin/berkeley-abc"),tap=sha(d/"roles_tap.sv"),checks=[])
        for k in (3,4):
            for t in (0,1):
                record["checks"].append(proof(d,files,out,k,t,0,True))
            for t in (3,5):
                record["checks"].append(proof(d,files,out,k,t,0,False))
            for i in range(6):
                record["checks"].append(proof(d,files,out,k,4,i,False))
        for k in range(3):record["checks"].append(proof(d,files,out,k,2,0,False))
        save(out/"proof.json",record)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
