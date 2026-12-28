"""Separate the event-ordering proof from the integrated command cut."""
from click_root import *
import re
TASKS=[("first",0),("slower",0),("first",1),("first",2),("poll",3),("echo",4),
       ("overwrite",5),("first",6),("first",7),("first",8)]
def cut(d):
    x=text(d/"click_reader.sv")
    head=x[:x.index(");")+2]
    head=change(head,"module click_reader #","module program_cut #")
    head=change(head,"    output wire [5:0] card,","    output wire violation,output wire [5:0] card,")
    return head+"""
    click_reader #(.KIND(KIND)) unit(.*);
    // Arbitrary register contents. No assertion of bank persistence here.
    assign violation=|program_bit && (!cmd_ready || !reader_step ||
        !recorded || !valid_then || !matched || duplicate || !may_program ||
        card!=show || (card!=1 && card!=8));
endmodule
"""
def one(d,out,name,test):
    kind,depth=MODES[name];key=f"{name}-{test}"
    y=f"""read_verilog -formal -sv click_capture.sv click_monitor.sv
chparam -set KIND {kind} -set STAGES {depth} -set TEST {test} click_monitor
hierarchy -top click_monitor
proc -norom; flatten; opt; check -assert; clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols monitor.aig"""
    execute(d,"yosys","-Q","-T","-p",y)
    c="read_aiger monitor.aig; print_stats; "+("pdr -T 48" if not test else "bmc3 -F 72 -T 20")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",c,timeout=60)
    s=re.sub(r'\x1b\[[0-9;]*m','',log);(out/(key+".txt")).write_text(s)
    frame=None
    if test==0:need("Property proved" in s and "Status = 1" in s,(key,s[-470:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",s)
        need(m and "Status = 0" in s,(key,s[-440:]))
        frame=int(m[1])
    print(key,"proved" if not test else "witness "+str(frame),flush=True)
    return dict(name=key,frame=frame,yosys=y,command=c,aig=sha(d/"monitor.aig"))
def cuts(d,out,files):
    results=[]
    for kind in (0,4):
        y=f"""read_verilog -sv {' '.join(files)} cut.sv
chparam -set KIND {kind} program_cut
hierarchy -top program_cut
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; opt_clean; check -assert
sat -seq 1 -prove violation 0 -show violation,program_bit,card,show,may_program,recorded,matched,valid_then,duplicate"""
        s=execute(d,"yosys","-Q","-T","-p",y,timeout=60)
        tail=s[s.rindex("Executing SAT pass"):]
        (out/f"cut{kind}.txt").write_text(tail)
        need(("no model found: SUCCESS!" if kind==0 else "model found: FAIL!") in tail,(kind,tail[-420:]))
        print("cut",kind,"proved" if not kind else "counterexample",flush=True)
        results.append(y)
    return results
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="click-proof-") as tmp:
        d=Path(tmp);prepare(d,[]);files=assemble(d)
        (d/"click_monitor.sv").write_bytes((HERE/"click_monitor.sv").read_bytes())
        outcomes=[one(d,out,*args) for args in TASKS]
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        scripts=cuts(d,out,files)
        save(out/"reports.json",dict(inputs=pins(d,files+["click_monitor.sv","cut.sv"]),
              abc=sha(d/"usr/bin/berkeley-abc"),checks=outcomes,cuts=scripts))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
