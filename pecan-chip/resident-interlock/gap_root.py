"""Join the feedback contact to the actual waiting reader. The fixture connects the return."""
from settle_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import settle_root
ROOT=settle_root.light_root.press_root.SHIFT/"gap-01"
MODES=("panel","previous","after","poll","current","optic","count","one","live")
EXTRA="""    input wire [5:0] drive_tap,pickup,
    input wire panel_supply,reference_b,returned,
    output wire send,commission,"""
def shell(d):
    s=settle_root.shell(d)
    s=change(s,"module settled_reader #","module gap_reader #")
    s=change(s,"    input wire clk,",EXTRA+"\n    input wire clk,")
    s=change(s,"    wire run=main_ok && present;","""    localparam KIND=0;
    wire run=main_ok && present;
    // Only a complete, blank-then-card review can commission the panel.
    // A missing contact cannot start a new arm while waiting on the button.
    assign commission=run && reader_step && phase==2 && !button && panel_ok &&
        sample_ok && seen==show && (show==1 || show==8);
    gap_panel #(.MODE(MODE)) panel(.supply(panel_supply),.arm(commission),
        .requested(show),.report_p(seen),.report_l(optic_l),.report_r(optic_r),.*);
    wire intact=MODE==1 || returned;""")
    s=change(s,"W=7,KIND=0,WIDTH=5","W=7,MODE=0,WIDTH=5")
    s=change(s,"wire valid=panel_ok","wire valid=(MODE!=8 || intact) && panel_ok")
    s=change(s,"wire sample_live=sample_ok && !interrupted && (!after_vote || continued);",
        """// The regular comparison checks the line on reader edges only.
    // Early loading and display acknowledgement must work with a low line.
    wire sample_live=sample_ok && !interrupted && (!after_vote || continued) &&
                     (!(reviewing || after_vote) || intact);""")
    return change(s,".cmd_ready(available && continued)",".cmd_ready(available && continued && intact)")
def assemble(d):
    fs=settle_root.assemble(d)
    fs.remove("settled_reader.sv")
    (d/"gap_panel.sv").write_bytes((HERE/"gap_panel.sv").read_bytes())
    (d/"gap_reader.sv").write_bytes(shell(d).encode())
    return fs+["gap_panel.sv","gap_reader.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);fs=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","gap_reader","-o","sim",*fs))
