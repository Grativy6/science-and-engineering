"""One slot on the resident die. A host-supplied label has veto power only."""
from edge_root import HERE,SHIFT,need,text,change,execute,save,prepare,pins,sha
from edge_price import mounted
from post_run import digest
from pathlib import Path
import edge_root,sys,tempfile
ROOT=SHIFT/"anchor-01"
# For 37 hex keep {common, A1, A2, B1, B2}. For 7e keep all private marks.
LAYOUTS={"loose":0,"four":0x36,"five":0x37,"six":0x7e,"fixed":0x7f}
def socket(mask):
    sweep=int(mask is None)
    prefix=mounted("island")
    prefix=change(prefix,"module installed_ink #(parameter integer W=5,FAULT=0)(","module sealed_ink #(parameter integer W=7)(")
    prefix=change(prefix,"input wire [W-1:0] reading,input wire readable,occupied,cmd_ready,ack,",
        """input wire [W-1:0] inside_read,card_read,trial_mask,input wire [7:0] card_label,
    input wire data_ready,occupied,cmd_ready,ack,""")
    prefix=change(prefix,"output wire [W-1:0] program_bit,","output wire [W-1:0] inside_set,card_set,")
    prefix=change(prefix,"    edge_reader #",f"""    wire [W-1:0] reading,program_bit;
    wire readable;
    local_row #(.W(W),.LOCAL(7'd{mask or 0}),.SWEEP({sweep})) row(.*);
    edge_reader #""")
    return prefix
def assemble(d,mask=0x37):
    files=edge_root.assemble(d)
    (d/"local_row.sv").write_bytes((HERE/"local_row.sv").read_bytes())
    (d/"sealed_ink.sv").write_bytes(socket(mask).encode())
    return files+["local_row.sv","sealed_ink.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","sealed_ink","-o","sim",*files))
