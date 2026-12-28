"""Inductive link check, ideal positive path and installed one-step obligations."""
from rails_root import *
import re
TASKS=((0,0),(0,1),(0,3),(0,4),(0,5),(0,6),(0,7),(1,2))
CUTS=((0,0),(2,0),(1,1),(0,2))
def model(d,out,s,t):
    name=f"beat-{s}-{t}"
    ys=f"""read_verilog -formal -sv rails_link.sv rails_monitor.sv
chparam -set STYLE {s} -set TEST {t} rails_monitor
hierarchy -top rails_monitor
proc -norom; flatten; opt; check -assert; async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols test.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    cmd="read_aiger test.aig; print_stats; "+("pdr -T 43" if not t else "bmc3 -F 42 -T 21")+"; print_status"
    result=re.sub(r'\x1b\[[0-9;]*m','',execute(d,"./usr/bin/berkeley-abc","-c",cmd,timeout=66))
    (out/(name+".txt")).write_text(result)
    frame=None
    if t==0:need("Property proved" in result and "Status = 1" in result,(name,result[-440:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",result)
        need(m and "Status = 0" in result,(name,result[-448:]))
        frame=int(m[1])
    print(name,"proved" if not t else f"witness {frame}",flush=True)
    return dict(name=name,script=ys,proof=cmd,frame=frame,aig=sha(d/"test.aig"))
def cut(d):
    x=text(d/"rails_reader.sv")
    s=x[:x.index(");")+2]
    s=change(s,"module rails_reader #","module rails_cut #")
    s=change(s,"STYLE=0,WIDTH=5","STYLE=0,WIDTH=5,TEST=0")
    s=change(s,"    output wire send,commission,","    output wire bad,send,commission,")
    return s+"""
    rails_reader #(.STYLE(STYLE)) gate(.*);
    wire released=reader_step && phase==5 && event_out==2 && ref_ok &&
                   |remaining && (show==1 || show==8);
    wire activity=vote || |program_bit || released;
    wire decision=frame_ok && scan_phase==3 && !alarm[2];
    assign bad=TEST==0 ? activity && (!decision || !returned || wire_in!=2'b10):
               TEST==1 ? released && !send && wire_in==2'b11 :
                         released && !send && wire_in==2'b10;
endmodule
"""
def installed(d,out,files,m,t):
    name=f"port-{m}-{t}"
    ys=f"""read_verilog -sv {' '.join(files)} cut.sv
chparam -set STYLE {m} -set TEST {t} rails_cut
hierarchy -top rails_cut
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; opt_clean; check -assert
sat -seq 1 -prove bad 0 -show send,wire_in,scan_phase,frame_ok,alarm,returned,vote,program_bit,phase,event_out,reader_step,bad"""
    s=execute(d,"yosys","-Q","-T","-p",ys,timeout=60)
    log=s[s.rindex("Executing SAT pass"):]
    (out/(name+".txt")).write_text(log)
    want="model found: FAIL!" if t else "no model found: SUCCESS!"
    need(want in log,(name,log[-440:]))
    print(name,"control" if t else "proved",flush=True)
    return dict(name=name,script=ys,result=want)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="rails-check-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)
        (d/"rails_monitor.sv").write_bytes((HERE/"rails_monitor.sv").read_bytes())
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        records=[model(d,out,m,k) for m,k in TASKS]
        records.extend(installed(d,out,files,m,t) for m,t in CUTS)
        save(out/"proof.json",dict(inputs=pins(d,files+["cut.sv","rails_monitor.sv"]),
                 abc=sha(d/"usr/bin/berkeley-abc"),checks=records))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
