"""Check the actual borrowed-port routing against a tracked physical slot."""
from pathlib import Path
import sys,shutil,tempfile
from pair_build import HERE,ROOT,need,save,sha,execute,change,augment
import bank_induct,bank_joint
def assemble(d):
    files=bank_induct.wrap(d)
    s=(d/"abstract.sv").read_text()
    a=s.index("    state_store mem(actual_h");b=s.index("    wire [31:0] vector=",a)
    real=augment(bank_joint.checked(bank_joint.ORIGINAL[-1].read_text()))
    route=real[real.index("    wire h_enabled="):real.index("    wire at_use;")]
    route=change(route,"state_store mem(clk,","state_store mem(actual_h,actual_c,actual_w,actual_wh,actual_wc,arbitrary_h,arbitrary_c,clk,")
    route=change(route,"wire [12:0] mark_write_addr;","")
    route=change(route,"cread,fault,mark_write_addr);","cread,fault);")
    s=change(s,s[a:b],route)
    s=change(s,"module whole_ember(","module whole_ember(input wire chosen_side,input wire [11:0] chosen_slot,")
    s=change(s,"assign invariant=&inv_bits;",(HERE/"pair_watch.svh").read_text()+"\n    assign invariant=(&inv_bits) && location_ok;")
    s=change(s,".hbank(used_bank)",".hbank(mem_hbank)")
    s=change(s,".cbank(cell_bank),.hrow(used_row),.crow(job)",".cbank(mem_cbank),.hrow(mem_hrow),.crow(mem_crow)")
    (d/"paired.sv").write_text(s)
    for p in ("pair_bus.sv","pair_proof.sv"):(d/p).write_bytes((HERE/p).read_bytes())
    return [n for n in files if n!="abstract.sv"]+["paired.sv","pair_bus.sv","pair_proof.sv"]
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="watch-pair-") as tmp:
        d=Path(tmp);files=assemble(d)
        (out/"paired.sv").write_bytes((d/"paired.sv").read_bytes())
        report={}
        def prove(key,top,prefix,command,good=True,change_src=False):
            names=[v if not (change_src and v=="paired.sv") else "mutated.sv" for v in files]
            ys="read_verilog -sv "+" ".join(names)+f"\n{prefix}\nhierarchy -top {top}\nproc -norom; flatten; opt; memory -nordff; opt; check -assert\nsat -timeout 55 "+command
            log=execute(d,"yosys","-Q","-T","-p",ys,timeout=65)
            block=log[log.rfind("Executing SAT pass"):]
            (out/(key+".txt")).write_text(block)
            need(("no model found: SUCCESS!" if good else "model found: FAIL!") in block,(key,block[-440:]))
            print("PASS" if good else "EXPECTED violation",key,flush=True);report[key]=ys
        for m in (0,1):prove("code"+str(m),"pair_bits",f"chparam -set SPLIT {m} pair_bits","-prove safe 1")
        arguments=" -prove invariant 1 -prove-skip 1 -show inv_bits -show status -show goal -show watch_slot -show watch_side -show stage -show pc -show job -show filled -show position -show actual_c -show actual_h -show watch_addr -show checking"
        prove("reset","whole_ember","","-seq 2 -set admissible 1 -set-at 1 reset_n 0 -set-at 2 reset_n 1"+arguments)
        step="-seq 2 -set admissible 1 -set reset_n 1 -set-at 1 invariant 1"+arguments
        prove("step","whole_ember","",step)
        s=(d/"paired.sv").read_text()
        mutants={
          "mismatched":("mem_hrow,hidden_out,cell_out,hread,cread,fault);","(mem_hrow^12'd1),hidden_out,cell_out,hread,cread,fault);"),
          "missed":("write_pair && actual_w==chosen","write_pair && actual_w==chosen && watch_slot!=0"),
          "nomask":("(recurrent?h_enabled:job>=1284)","(recurrent?1'b1:job>=1284)")}
        for label,(old,new) in mutants.items():
            (d/"mutated.sv").write_text(change(s,old,new))
            prove(label,"whole_ember","",step,False,True)
        save(out/"proof.json",dict(inputs={p:sha(d/p) for p in files},scripts=report,mutations=mutants))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
