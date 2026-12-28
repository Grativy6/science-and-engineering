"""Veto-only card sampler joined to the real seven-position blink controller."""
from press_root import HERE,need,text,change,execute,prepare,save,pins,sha,digest,sys,tempfile,Path
import press_root
ROOT=press_root.SHIFT/"click-01"
MODES={"first":(0,2),"poll":(1,2),"echo":(2,2),"overwrite":(3,2),"slower":(0,3),"previous":(4,2)}
def shell(d):
    original=text(d/"island.sv")
    head=original[original.index("module edge_reader"):original.index(");")+2]
    head=change(head,"module edge_reader #(parameter integer W=7,KIND=0,WIDTH=5)(","""module click_reader #(parameter integer W=7,KIND=0,WIDTH=5,STAGES=2)(
    output wire [5:0] card,output wire recorded,valid_then,matched,duplicate,may_program,""")
    return head+"""
    wire run=main_ok && present;
    click_capture #(.KIND(KIND==4?0:KIND),.STAGES(STAGES)) mailbox_ff(
        .press(button),.armed(phase==3 && ref_ok && owner_live && sensor_ok),
        .valid(sample_ok && panel_ok),.sensed(seen),.shown(show),.*);
    // Keep the original review, owner stop and final authorization logic.
    // A missing endorsement can only withhold programming readiness.
    wire available=cmd_ready && (KIND==4 || may_program);
    wire panel_live=panel_ok && (KIND==4 || !duplicate);
    edge_reader reader(.cmd_ready(available),.panel_ok(panel_live),.*);
endmodule
"""
def assemble(d):
    fs=press_root.assemble(d)
    (d/"click_capture.sv").write_bytes((HERE/"click_capture.sv").read_bytes())
    (d/"click_reader.sv").write_bytes(shell(d).encode())
    return fs+["click_capture.sv","click_reader.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","click_reader","-o","sim",*files))
