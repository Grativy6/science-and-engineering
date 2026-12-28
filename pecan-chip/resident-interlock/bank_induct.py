"""One-edge inductive check of schedules at full dimensions, not numerical inference."""
from bank_joint import checked
from bank_source import CORE,HERE,ORIGINAL,need,sha,save,change,execute
from pathlib import Path
import tempfile,subprocess as sp,re,sys,hashlib
def wrap(d):
    cpu=ORIGINAL[0].read_text()
    cpu=change(cpu,"module ember_core(","module ember_core(output wire [31:0] r0,r1,r2,r3,")
    cpu=change(cpu,"reg [31:0] r[0:7];","reg [31:0] r[0:7];\n    assign r0=r[0];assign r1=r[1];assign r2=r[2];assign r3=r[3];")
    # Only opcodes 0 through 5 occur on this fixed ROM. No CPU arithmetic
    # extension is used for the jobs. The ordinary increment is retained.
    cpu=change(cpu,next(l for l in cpu.splitlines() if "ember_math alu" in l),
               "    assign math_data=0; assign math_fault=0;")
    (d/"cpu.sv").write_text(cpu)
    s=checked(ORIGINAL[-1].read_text())
    s=change(s,"input wire [3:0] fault,","""output wire invariant,admissible,output wire [7:0] inv_bits,
    input wire [31:0] arbitrary_h,arbitrary_c,arbitrary_curve,
    input wire [127:0] arbitrary_data,input wire sample_done,input wire [8:0] sample_id,""")
    s=change(s,"wire busy=stage!=IDLE;","wire [3:0] fault=0;\n    wire busy=stage!=IDLE;")
    s=change(s,"ember_core cpu(clk,reset_n,","wire [31:0] r0,r1,r2,r3;\n    ember_core cpu(r0,r1,r2,r3,clk,reset_n,")
    s=change(s,"state_store mem(clk,","wire [12:0] actual_h,actual_c,actual_w;\n    wire actual_wh,actual_wc;\n    state_store mem(actual_h,actual_c,actual_w,actual_wh,actual_wc,arbitrary_h,arbitrary_c,clk,")
    s=change(s,"genvar k;","wire [31:0] factor_x,factor_y,factor_t;\n    genvar k;")
    s=change(s,"row_mac alu(x,y,t,res[k],bad[k]);","""assign res[k]=arbitrary_data[32*k+:32];
        assign bad[k]=0;
        if(k==0)begin assign factor_x=x;assign factor_y=y;assign factor_t=t;end""")
    s=change(s,re.search("row_curve activation\\(.*?;",s,re.S)[0],
             "assign curve_result=arbitrary_curve;assign curve_error=0;assign curve_address=0;")
    s=change(s,re.search("piece_picker sampler\\(.*?;",s,re.S)[0],
             """assign choice_valid=sample_done;assign choice=sample_id;assign picker_error=0;
    assign exp_address=0;assign top_id=0;assign kept=0;assign draw=0;""")
    s=s.replace("endmodule",(HERE/"bank_induction.svh").read_text()+"\nendmodule",1)
    # Cut at the exact array indices. Keep the production address and
    # write expressions, replacing the contents with unconstrained reads.
    s=change(s,"module state_store(","module state_store(output wire [12:0] haddr,caddr,waddr,output wire wh_out,wc_out,input wire [31:0] any_h,any_c,")
    for array,qa,addr,value in (("hidden","qh","haddr","any_h"),("cells","qc","caddr","any_c")):
        row=next(l for l in s.splitlines() if "assign "+qa+"=" in l)
        expr=row.strip().split(array+"[")[1][:-2]
        s=change(s,row,f"    assign {addr}={expr};assign {qa}={value};")
    s=change(s,next(l for l in s.splitlines() if "wire [12:0] wr=" in l),
              next(l for l in s.splitlines() if "wire [12:0] wr=" in l)+"\n    assign waddr=wr;")
    s=s[:s.index("    always @(posedge clk)begin\n        if(wh)")]+"    assign wh_out=wh;assign wc_out=wc;\nendmodule\n"
    (d/"abstract.sv").write_text(s)
    for f in ("bank_guard.sv","bank_verify.sv"):(d/f).write_bytes((HERE/f).read_bytes())
    return ["cpu.sv","abstract.sv","bank_guard.sv","bank_verify.sv"]
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="full-geometry-") as tmp:
        d=Path(tmp);files=wrap(d)
        for entry in ("abstract.sv","cpu.sv"):(out/entry).write_bytes((d/entry).read_bytes())
        head="read_verilog -sv "+" ".join(files)+"\nhierarchy -top whole_ember\nproc -norom; flatten; opt; memory -nordff; opt; check -assert\n"
        show=" -show inst -show cpu_wr -show cpu_data -show io -show inv_bits -show pc -show job -show col -show stage -show r1 -show r2 -show r3 -show time_index -show bank -show position -show filled -show checking -show generated -show finished -show cpu_fault -show write_pair"
        report={}
        for label,cond in [("reset","-set-at 1 reset_n 0 -set-at 2 reset_n 1"),("step","-set reset_n 1 -set-at 1 invariant 1")]:
            ys=head+f"sat -seq 2 -set admissible 1 {cond} -prove invariant 1 -prove-skip 1 -timeout 45"+show
            log=execute(d,"yosys","-Q","-T","-p",ys,timeout=65)
            result=log[log.rfind("Executing SAT pass"):]
            (out/(label+".txt")).write_text(result)
            if "no model found: SUCCESS!" not in result:
                print(result[-2220:]);raise ValueError(label)
            print("PASS",label,flush=True);report[label]=ys
        # The same harness must fail if it omits a mask, crosses the
        # actual return, loses a physical write or breaks the idle check.
        controls={
          "mask":("wire h_enabled=time_index!=0 || fault==1;","wire h_enabled=1;"),
          "row":("assign haddr=(read_bank?2492:0)+ix;","assign haddr=(read_bank?2492:0)+(ix^12'd1);"),
          "write":("assign wc_out=wc;","assign wc_out=wc && unit_id!=0;"),
          "check":("IDLE:if(k==0 && checking)","IDLE:if(1'b0)")}
        base=(d/"abstract.sv").read_text()
        for label,(old,new) in controls.items():
            (d/"mutant.sv").write_text(change(base,old,new))
            ys=report["step"].replace("abstract.sv","mutant.sv")
            r=execute(d,"yosys","-Q","-T","-p",ys,timeout=65)
            r=r[r.rfind("Executing SAT pass"):]
            (out/(label+".txt")).write_text(r)
            need("model found: FAIL!" in r,label)
            print("EXPECTED failure",label,flush=True)
        save(out/"proof.json",dict(scripts=report,controls=controls,inputs={n:sha(d/n) for n in files},
             original={f.name:sha(f) for f in (ORIGINAL[0],ORIGINAL[-1],HERE/"bank_induction.svh",HERE/"bank_joint.py",HERE/"bank_source.py")}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
