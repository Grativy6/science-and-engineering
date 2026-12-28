"""Qualify the original hardware button path, with all three reports and the retained grant."""
from light_root import HERE,need,text,change,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import light_root
ROOT=light_root.press_root.SHIFT/"settle-01"
MODES=("guard","prior","before","poll","level","short","request","expire")
STATUS="output wire settled,at_press,pending,deliver,agree,"
def shell(d):
    s=light_root.shell(d)
    s=change(s,"module light_reader #","module settled_reader #")
    s=change(s,"    output wire may_program,","    "+STATUS+"output wire may_program,")
    s=change(s,"light_capture #(.KIND(KIND))","light_capture #(.KIND(0))")
    s=change(s,"    edge_reader reader(.cmd_ready(available),.panel_ok(panel_live),.*);","""    wire reviewing=phase==3;
    wire valid=panel_ok && owner_live && sensor_ok && ref_ok && sample_ok && &optic_valid;
    settle_guard #(.KIND(KIND)) guard(
       .step(reader_step),.press(button),.armed(reviewing),.again(duplicate),
       .request(show),.primary(seen),.optical_l(optic_l),.optical_r(optic_r),
       .distinct(groups[0]!=groups[1]),.*);
    // The owner card still sees early presses before the review is armed.
    // Do not use a disabled reader step to store an approval for later.
    wire interrupted=KIND!=1 && reviewing && !reader_step && (button || pending);
    wire panel_button=reviewing ? deliver : button;
    // A report that reaches us after a qualified press still vetoes
    // later strobes and release. The already-set positions stay spent.
    wire after_vote=phase==4 || phase==5;
    wire continued=KIND!=0 || (settled && at_press && agree);
    wire sample_live=sample_ok && !interrupted && (!after_vote || continued);
    edge_reader reader(.cmd_ready(available && continued),.panel_ok(panel_live),
        .button(panel_button),.sample_ok(sample_live),.*);""")
    return s
def assemble(d):
    fs=light_root.assemble(d)
    fs.remove("light_reader.sv")
    (d/"settle_guard.sv").write_bytes((HERE/"settle_guard.sv").read_bytes())
    (d/"settled_reader.sv").write_bytes(shell(d).encode())
    return fs+["settle_guard.sv","settled_reader.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","settled_reader","-o","sim",*files))
