"""One symbolic panel, one installed gate condition, and an impossibility pair."""
from gap_root import *
import re
TASKS=((0,0),(7,0),(0,1),(7,1),(0,2),(7,2),(2,3),(3,3),(6,4),(4,5),(5,6))
def order(d,out,m,t):
    name=f"event-{m}-{t}"
    ys=f"""read_verilog -formal -sv gap_panel.sv gap_order.sv
chparam -set KIND {m} -set TEST {t} gap_order
hierarchy -top gap_order
proc -norom; flatten; opt; check -assert; clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols event.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    cmd="read_aiger event.aig; print_stats; "+("pdr -T 48" if not t else "bmc3 -F 55 -T 25")+"; print_status"
    s=re.sub(r'\x1b\[[0-9;]*m','',execute(d,"./usr/bin/berkeley-abc","-c",cmd,timeout=75))
    (out/(name+".txt")).write_text(s)
    frame=None
    if t:
        m=re.search("asserted in frame ([0-9]+)",s)
        need(m and "Status = 0" in s,(name,s[-338:]))
        frame=int(m[1])
    else:need("Property proved" in s and "Status = 1" in s,(name,s[-438:]))
    print(name,"proved" if not t else f"frame {frame}",flush=True)
    return dict(name=name,script=ys,abc=cmd,aig=sha(d/"event.aig"),frame=frame)
def cut(d):
    raw=text(d/"gap_reader.sv")
    head=change(raw[:raw.index(");")+2],"module gap_reader #","module path_cut #")
    head=change(head,"    output wire send,commission,","    output wire bad,send,commission,")
    return head+"""
    gap_reader #(.MODE(MODE)) actual(.*);
    // The original outlet can only start from this qualified edge.
    wire release_edge=reader_step && phase==5 && event_out==2 &&
        (show==1 || show==8) && ref_ok && |remaining;
    wire invalid_arm=commission && (!reader_step || !main_ok || !present ||
        phase!=2 || !sample_ok || !panel_ok || button || seen!=show || (show!=1 && show!=8));
    assign bad=invalid_arm || (!returned && (vote || |program_bit || release_edge));
endmodule
"""
def installed(d,out,files,mode):
    name=f"port-{mode}"
    script=f"""read_verilog -sv {' '.join(files)} cut.sv
chparam -set MODE {mode} path_cut
hierarchy -top path_cut
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; opt_clean; check -assert
sat -seq 1 -prove bad 0 -show returned,vote,program_bit,phase,event_out,reader_step,commission,bad"""
    s=execute(d,"yosys","-Q","-T","-p",script,timeout=53)
    log=s[s.rindex("Executing SAT pass"):]
    (out/(name+".txt")).write_text(log)
    target="model found: FAIL!" if mode==1 else "no model found: SUCCESS!"
    need(target in log,(name,log[-720:]))
    print(name,"prior bypass" if mode==1 else "proved",flush=True)
    return dict(name=name,script=script,result=target)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="gap-proof-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)
        (d/"gap_order.sv").write_bytes((HERE/"gap_order.sv").read_bytes())
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        results=[order(d,out,*q) for q in TASKS]
        results.extend(installed(d,out,files,k) for k in (0,7,1))
        save(out/"proof.json",dict(inputs=pins(d,files+["cut.sv","gap_order.sv"]),
             abc=sha(d/"usr/bin/berkeley-abc"),checks=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
