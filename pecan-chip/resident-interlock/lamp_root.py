"""Keep the complete clocked blink gate and attach an output-only observer."""
from ceiling_root import HERE,SHIFT,prepare,text,change,sha,execute,save,need,pins
import ceiling_root,tempfile,sys
from pathlib import Path
ROOT=SHIFT/"stopped-01"
MODES={"gate":(0,0),"parallel":(1,0),"edge":(2,0),"restore":(3,0),
       "reset":(4,0),"pulse":(5,0),"extra":(0,1)}
def header(original):
    body=original[original.index("module timed_ink"):original.index(");")+2]
    return change(body,"module timed_ink #(parameter integer W=7,FAULT=0,STYLE=0)(","""module supervised_ink #(parameter integer W=7,MODE=0,EXTRA=0)(
    input wire ref_clk,ref_ok,output wire [5:0] visible,
    output wire window_live,captured,expired,""")
def wrapper(d):
    head=header(text(d/"timed_ink_top.sv"))
    return head+"""
    wire run=main_ok && present;
    wire ok=run && bound && (|assigned) && owner_live && panel_ok && sensor_ok &&
        enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire live_a=ok && policy[0] && !withdraw[0] && !deny[0];
    wire live_b=ok && policy[3] && !withdraw[3] && !deny[1];
    timed_ink #(.W(W)) original(.*);
    lamp_stop #(.MODE(MODE),.EXTRA(EXTRA)) observer(.raw(effects),.*);
endmodule
"""
def assemble(d):
    files=ceiling_root.assemble(d)
    (d/"lamp_stop.sv").write_bytes((HERE/"lamp_stop.sv").read_bytes())
    (d/"joined.sv").write_bytes(wrapper(d).encode())
    return files+["lamp_stop.sv","joined.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","supervised_ink","-o","sim",*files))
