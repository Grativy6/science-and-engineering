"""Review on every local edge, through the last commit. Preserve the rest of the gate."""
from press_root import *
import edge_proof,re
TASKS=(("sound","local",0,True),("latest","local",1,False),("both_limits","local",2,False),
       ("corrected","old",3,False),("stopped","stopped_age",4,False),("down","held",5,False),
       ("ignored","forgot_seal",6,False),("normal","local",7,False),("permitted","local",8,False))
def model():
    src=edge_proof.model()
    return src[:src.index("    assign violation=")]+text(HERE/"press_watch.svh")
def stepcheck():
    # Baseline controller against the revised enabled controller with
    # reader_step tied high. Same input and reset model as One Last Edge.
    return change(edge_proof.compare(),"en<=!warm || step_requested;","en<=1;")
def run(d,out,fs,name,test,induct):
    eq=test<0
    top="enable_check" if eq else "edge_proof"
    ys=f"""read_verilog -sv {'-formal' if eq else ''} {' '.join(fs)}
{'' if eq else f'chparam -set TEST {test} edge_proof'}
hierarchy -top {top}
proc -norom; flatten; opt; memory -nordff; opt; check -assert
{'clk2fflogic' if eq else 'async2sync'}; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols observe.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger observe.aig; print_stats; "+("pdr -T 318" if induct else "bmc3 -F 90 -T 53")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=340)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/(name+".txt")).write_text(log)
    frame=None
    if induct:need("Status = 1" in log and "Property proved" in log,(name,log[-550:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(name,log[-550:]))
        frame=int(m[1])
    print(name,"proved" if induct else f"witness {frame}",flush=True)
    return dict(name=name,test=test,frame=frame,aig=sha(d/"observe.aig"),ys=ys,abc=engine)
def main(out):
    out.mkdir();versions={};results=[]
    (out/"monitor.sv").write_text(model());(out/"normal.sv").write_text(stepcheck())
    for mode in dict.fromkeys(t[1] for t in TASKS):
        with tempfile.TemporaryDirectory(prefix="press-review-") as wd:
            d=Path(wd);prepare(d,[])
            fs=assemble(d,mode);(d/"monitor.sv").write_text(model())
            versions[mode]=pins(d,fs+["monitor.sv"])
            abc=sha(d/"usr/bin/berkeley-abc")
            for name,key,test,induct in TASKS:
                if key==mode:results.append(run(d,out,fs+["monitor.sv"],name,test,induct))
            if mode=="local":
                old=edge_proof.old_copy(d);(d/"normal.sv").write_text(stepcheck())
                versions["step"]=pins(d,fs+old+["normal.sv"])
                results.append(run(d,out,fs+old+["normal.sv"],"step",-1,True))
    save(out/"audit.json",dict(versions=versions,engine=abc,checks=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
