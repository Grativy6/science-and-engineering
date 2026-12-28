"""Two link endpoints attached to the existing three-view, settling, local-memory gate."""
from gap_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import gap_root
ROOT=gap_root.ROOT.parent/"pilot-01"
MODES=("steady","high","low","middle")
PORTS="""    input wire tx_beat,rx_beat,input wire [1:0] wire_in,
    output wire [1:0] wire_out,alarm,scan_phase,output wire frame_ok,returned,"""
def shell(d):
    raw=text(d/"gap_reader.sv")
    head=raw[:raw.index(");")+2]
    head=change(head,"module gap_reader #","module pilot_reader #")
    head=change(head,"W=7,MODE=0,WIDTH=5","W=7,STYLE=2,WIDTH=5")
    head=change(head,"    input wire panel_supply,reference_b,returned,",PORTS+"\n    input wire panel_supply,reference_b,")
    return head+"""
    wire run=main_ok && present;
    gap_reader #(.MODE(0)) gate(.*);
    pilot_tx #(.STYLE(STYLE)) panel_line(.beat(tx_beat),.run(run),.supply(panel_supply),
                                         .intact(send),.symbol(wire_out));
    wire [1:0] observed=STYLE==3 ? wire_in:{1'b0,wire_in[0]};
    pilot_rx #(.STYLE(STYLE)) reader_line(.beat(rx_beat),.run(run),.symbol(observed),
        .permit(returned),.alarm(alarm),.phase(scan_phase),.valid(frame_ok));
endmodule
"""
def assemble(d):
    fs=gap_root.assemble(d)
    (d/"pilot_link.sv").write_bytes((HERE/"pilot_link.sv").read_bytes())
    (d/"pilot_reader.sv").write_bytes(shell(d).encode())
    return fs+["pilot_link.sv","pilot_reader.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);fs=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","pilot_reader","-o","sim",*fs))
