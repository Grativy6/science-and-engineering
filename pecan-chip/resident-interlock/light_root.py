"""Connect post-display evidence to the write veto. Actual light stays on the test side."""
from click_root import HERE,text,need,change,assemble as old,sha,digest,pins,execute,prepare,save
from pathlib import Path
import sys,tempfile
import press_root
ROOT=press_root.SHIFT/"light-01"
MODES=("all","quorum","single","labels","bits","two")
EXTRA="""    input wire [5:0] optic_l,optic_r,input wire [1:0] optic_valid,groups,
    output wire [17:0] reports,output wire [2:0] quality,output wire separate,
    output wire recorded,known,unanimous,matched,duplicate,output wire [5:0] card,"""
def shell(d):
    source=text(d/"island.sv")
    header=source[source.index("module edge_reader"):source.index(");")+2]
    header=change(header,"module edge_reader #(parameter integer W=7,KIND=0,WIDTH=5)(",
        "module light_reader #(parameter integer W=7,KIND=0,WIDTH=5)(\n"+EXTRA+"\n    output wire may_program,")
    return header+"""
    wire run=main_ok && present;
    light_capture #(.KIND(KIND)) snapshot(
        .press(button),.armed(phase==3 && ref_ok && owner_live && sensor_ok && panel_ok),
        .valid({optic_valid,sample_ok && panel_ok}),.sensed(seen),.shown(show),.*);
    // Retain the old review path. No observation can issue a vote.
    wire available=cmd_ready && may_program;
    wire panel_live=panel_ok && !duplicate;
    edge_reader reader(.cmd_ready(available),.panel_ok(panel_live),.*);
endmodule
"""
def assemble(d):
    fs=press_root.assemble(d)
    (d/"light_capture.sv").write_bytes((HERE/"light_capture.sv").read_bytes())
    (d/"light_reader.sv").write_bytes(shell(d).encode())
    return fs+["light_capture.sv","light_reader.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","light_reader","-o","test",*files))
