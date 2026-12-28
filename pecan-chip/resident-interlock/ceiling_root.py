"""Reuse the existing three-bit register, without rewriting old evidence."""
from pathlib import Path
from seven_root import assemble as parent,ROOT as SEVEN,sha,execute,change,text,save,prepare,pins,need,SHIFT,HERE
import tempfile,sys
ROOT=SHIFT/"ceiling-01"
NAMES=("compact","elapsed","one_tick","renew","unbounded")
def assemble(d):
    files=parent(d);result=[]
    for name in files:
        if name in ("step_bell.sv","step_quiet_job.sv","step_quiet_review.sv"):
            s=text(d/name)
            s=change(s,"input wire seal_done,","input wire [1:0] cost,input wire renew,output wire [2:0] credit,\n    input wire seal_done,")
            if name=="step_quiet_review.sv":
                s=change(s,"assign phase=state;","assign phase=state;\n    assign credit=age;")
                s=change(s,"else if(confirm)state<=SEAL;","else if(confirm)begin state<=SEAL;age<=7;end")
                s=change(s,"SEAL:if(seal_done)state<=VERIFY;","""SEAL:begin
              if(seal_done)state<=VERIFY;
              else if(renew)age<=7;
              else age<=age-cost;
          end""")
        elif name=="ink_top.sv":
            s=text(d/name)
            s=change(s,"module ink_top #(parameter integer W=5,FAULT=0)(",
               "module timed_ink #(parameter integer W=7,FAULT=0,STYLE=0)(\n    output wire expiry,output wire [2:0] credit,output wire [1:0] cost,")
            s=change(s,"ink_store #(.W(W),.FAULT(FAULT)) slot(.request(wr),.*);","""wire storage_done,renew;
    ink_store #(.W(W),.FAULT(FAULT)) slot(.seal_done(storage_done),.request(wr),.*);
    ink_deadline #(.STYLE(STYLE)) timer(.*);
    assign seal_done=storage_done || expiry;""")
        else:result.append(name);continue
        filename="timed_"+name
        (d/filename).write_bytes(s.encode());result.append(filename)
    (d/"ink_deadline.sv").write_bytes((HERE/"ink_deadline.sv").read_bytes())
    return result+["ink_deadline.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="ceiling-") as tmp:
        d=Path(tmp);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","timed_ink","-o","sim",*files))
