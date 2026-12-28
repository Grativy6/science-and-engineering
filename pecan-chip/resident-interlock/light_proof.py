"""Independent word laws, temporal contact monitor and installed write-port checks."""
from light_root import *
import re
def cut(d):
    x=text(d/"light_reader.sv")
    head=x[:x.index(");")+2]
    head=change(head,"module light_reader #","module light_cut #")
    return change(head,"    output wire may_program,","    output wire may_program,output wire violation,")+"""
    light_reader #(.KIND(KIND)) unit(.*);
    assign violation=|program_bit && (!cmd_ready || !reader_step ||
        !recorded || !known || !unanimous || !matched || duplicate || !may_program ||
        !separate || quality!=7 || card!=show || reports!={3{show}} ||
        (card!=1 && card!=8));
endmodule
"""
def symbolic(d,out,files,kind,k):
    base=kind=="laws";name=f"{kind}-{k}"
    top="light_laws" if base else "light_cut"
    values="actual,primary,left,right,quality,separate,bad" if base else "program_bit,card,show,reports,quality,separate,violation"
    prop="bad" if base else "violation"
    param="TEST" if base else "KIND"
    script=f"""read_verilog -sv {' '.join(files)}
chparam -set {param} {k} {top}
hierarchy -top {top}
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; opt_clean; check -assert
sat {'' if base else '-seq 1'} -prove {prop} 0 -show {values}"""
    s=execute(d,"yosys","-Q","-T","-p",script,timeout=58)
    log=s[s.rindex("Executing SAT pass"):]
    (out/(name+".txt")).write_text(log)
    result="model found: FAIL!" if k else "no model found: SUCCESS!"
    need(result in log,(name,log[-485:]))
    print(name,"witness" if k else "proved",flush=True)
    return dict(name=name,script=script,result=result)
def order(d,out,k):
    name=f"order-{k}"
    script=f"""read_verilog -formal -sv light_capture.sv light_monitor.sv
chparam -set TEST {k} light_monitor
hierarchy -top light_monitor
proc -norom; flatten; opt; check -assert; clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols monitor.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    c="read_aiger monitor.aig; print_stats; "+("pdr -T 75" if not k else "bmc3 -F 60 -T 18")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",c,timeout=91)
    s=re.sub(r'\x1b\[[0-9;]*m','',log);(out/(name+".txt")).write_text(s)
    frame=None
    if not k:need("Property proved" in s and "Status = 1" in s,(name,s[-485:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",s);need(m and "Status = 0" in s,name)
        frame=int(m[1])
    print(name,"proved" if not k else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,command=c,script=script,aig=sha(d/"monitor.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="light-proofs-") as td:
        d=Path(td);prepare(d,[]);fs=assemble(d)
        for p in ("light_laws.sv","light_monitor.sv"):(d/p).write_bytes((HERE/p).read_bytes())
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        results=[symbolic(d,out,["light_capture.sv","light_laws.sv"],"laws",k) for k in range(7)]
        results.extend(symbolic(d,out,fs+["cut.sv"],"port",k) for k in (0,1))
        results.extend(order(d,out,k) for k in range(5))
        save(out/"proofs.json",dict(inputs=pins(d,fs+["light_laws.sv","light_monitor.sv","cut.sv"]),
            abc=sha(d/"usr/bin/berkeley-abc"),checks=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
