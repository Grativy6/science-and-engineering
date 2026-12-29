"""Event-order proof plus the installed rechecked permission path."""
from atlamp_root import *
import re
TASKS=((0,0),(0,1),(0,2),(0,3),(0,4),(3,5),(2,6),(1,7))
CUTS=((0,0),(2,0),(1,1),(0,2))
def model(d,out,s,t):
    name=f"beat-{s}-{t}"
    ys=f"""read_verilog -formal -sv atlamp_gate.sv atlamp_monitor.sv
chparam -set CUT {s} -set TEST {t} atlamp_monitor
hierarchy -top atlamp_monitor
proc -norom; flatten; opt; check -assert; clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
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
    x=text(d/"catchup_reader.sv")
    s=x[:x.index(");")+2]
    s=change(s,"module atlamp_reader #","module atlamp_cut #")
    s=change(s,"CUT=0)(","CUT=0,TEST=0)(")
    s=change(s,"    output wire send,commission,","    output wire bad,send,commission,")
    return s+"""
    atlamp_reader #(.CUT(CUT)) gate(.*);
    wire release_ok=reader_step && phase==5 && event_out==2 && ref_ok &&
                   |remaining && advance && waiting && kept && qualified && fresh;
    wire link_ok=frame_ok && scan_phase==3 && !alarm[2] && returned && wire_in==2;
    assign bad=TEST==0 ? ((lamp_request && !(release_ok && link_ok)) ||
                         (|lamp && (!local_ok || !gate_ok))) :
               TEST==1 ? (!local_ok && |lamp) :
                         (!local_ok && lamp_request && !gate_ok && !lamp);
endmodule
"""
def installed(d,out,files,m,t):
    name=f"port-{m}-{t}"
    ys=f"""read_verilog -sv {' '.join(files)} cut.sv
chparam -set CUT {m} -set TEST {t} atlamp_cut
hierarchy -top atlamp_cut
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; opt_clean; check -assert
sat -seq 1 -prove bad 0 -show send,wire_in,scan_phase,frame_ok,alarm,returned,vote,program_bit,phase,event_out,reader_step,advance,waiting,kept,qualified,fresh,local_ok,gate_ok,lamp_request,lamp,bad"""
    s=execute(d,"yosys","-Q","-T","-p",ys,timeout=60)
    log=s[s.rindex("Executing SAT pass"):]
    (out/(name+".txt")).write_text(log)
    want="model found: FAIL!" if t else "no model found: SUCCESS!"
    need(want in log,(name,log[-440:]))
    print(name,"control" if t else "proved",flush=True)
    return dict(name=name,script=ys,result=want)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="outlet-check-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)
        (d/"atlamp_monitor.sv").write_bytes((HERE/"atlamp_monitor.sv").read_bytes())
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        records=[model(d,out,m,k) for m,k in TASKS]
        records.extend(installed(d,out,files,m,t) for m,t in CUTS)
        save(out/"proof.json",dict(inputs=pins(d,files+["cut.sv","atlamp_monitor.sv"]),
                 abc=sha(d/"usr/bin/berkeley-abc"),checks=records))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
