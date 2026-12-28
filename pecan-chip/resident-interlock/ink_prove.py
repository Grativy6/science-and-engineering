"""Safety and control witnesses from one originally blank persistent bank."""
from ink_root import *
import re
def history():
    s=text(HERE/"bell_proof.sv")
    start=s.index("    wire active=")
    block=s[start:s.index("    wire crossed=")]
    return block
def model():
    return change(text(HERE/"ink_proof.sv"),"    HISTORY",history())
def run(d,out,files,w,fail,t,rollback,nogap,prove):
    name=f"{w}-{fail}-{t}-{rollback}-{nogap}"
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set W {w} -set FAULT {fail} -set TEST {t} -set ROLLBACK {rollback} -set NO_GAP {nogap} ink_proof
hierarchy -top ink_proof
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols trial.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    command="read_aiger trial.aig; print_stats; "+("pdr -T 72" if prove else "bmc3 -F 102 -T 36")+"; print_status"
    s=execute(d,"./usr/bin/berkeley-abc","-c",command,timeout=86)
    s=re.sub(r'\x1b\[[0-9;]*m','',s)
    (out/(name+".txt")).write_text(s)
    frame=None
    if prove:need("Property proved" in s and "Status = 1" in s,(name,s[-570:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",s)
        need(m and "Status = 0" in s,(name,s[-470:]))
        frame=int(m[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,ys=ys,engine=command,aiger=sha(d/"trial.aig"),frame=frame)
def tasks():
    for w in (2,3,5):yield (w,0,0,0,0,True)
    for w in (2,3,5):
        for t in (1,2):yield (w,0,t,0,0,False)
    for probe in ((2,1,3,0,0,False),(5,2,4,0,0,False),(5,3,5,0,0,False),(5,0,3,1,0,False)):
        yield probe
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="ink-proof-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["proof.sv"]
        (d/"proof.sv").write_text(model());(out/"checked.sv").write_text(model())
        tests=[run(d,out,files,*params) for params in tasks()]
        save(out/"formal.json",dict(inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc"),tests=tests))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
