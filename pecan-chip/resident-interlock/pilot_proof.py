"""Inductive link check, ideal positive path and installed one-step obligations."""
from pilot_root import *
import re
TASKS=tuple((s,t) for s in (1,2,3) for t in (0,1,2))+((1,3),(2,4),(3,5),(2,6))
CUTS=((2,0),(3,0),(1,1),(2,2),(3,3))
def model(d,out,s,t):
    name=f"beat-{s}-{t}"
    ys=f"""read_verilog -formal -sv pilot_link.sv pilot_monitor.sv
chparam -set STYLE {s} -set TEST {t} pilot_monitor
hierarchy -top pilot_monitor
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
    x=text(d/"pilot_reader.sv")
    s=x[:x.index(");")+2]
    s=change(s,"module pilot_reader #","module pilot_cut #")
    s=change(s,"STYLE=2,WIDTH=5","STYLE=2,WIDTH=5,TEST=0")
    s=change(s,"    output wire send,commission,","    output wire bad,send,commission,")
    return s+"""
    pilot_reader #(.STYLE(STYLE)) gate(.*);
    wire released=reader_step && phase==5 && event_out==2 && ref_ok &&
                   |remaining && (show==1 || show==8);
    wire activity=vote || |program_bit || released;
    wire decision=frame_ok && scan_phase==3 && !alarm;
    wire good_value=STYLE==3 ? wire_in==2 : !wire_in[0];
    assign bad=TEST==0 ? activity && (!decision || !returned || !good_value):
          TEST==1 ? released && wire_in==1 && !send:
          TEST==2 ? released && wire_in==0 && !send:
                    released && wire_in==2 && !send;
endmodule
"""
def installed(d,out,files,m,t):
    name=f"port-{m}-{t}"
    ys=f"""read_verilog -sv {' '.join(files)} cut.sv
chparam -set STYLE {m} -set TEST {t} pilot_cut
hierarchy -top pilot_cut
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
    with tempfile.TemporaryDirectory(prefix="pilot-check-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)
        (d/"pilot_monitor.sv").write_bytes((HERE/"pilot_monitor.sv").read_bytes())
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        records=[model(d,out,m,k) for m,k in TASKS]
        records.extend(installed(d,out,files,m,t) for m,t in CUTS)
        save(out/"proof.json",dict(inputs=pins(d,files+["cut.sv","pilot_monitor.sv"]),
                 abc=sha(d/"usr/bin/berkeley-abc"),checks=records))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
