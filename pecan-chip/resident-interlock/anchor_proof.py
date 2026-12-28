"""End-to-end proof of the A and B grants with a completely arbitrary removable side."""
from anchor_root import *
from edge_proof import model as before
import re
TASKS=(("protected",55,0,True),("last_a",55,1,False),("early_b",55,2,False),
       ("two_left",55,3,False),("four_too_few",54,4,False))
def model():
    s=before()
    s=change(s,"module edge_proof #(parameter integer KIND=0,W=7,FAULT=0,TEST=0,ROLLBACK=0,NO_GAP=1)(",
      "module anchor_proof #(parameter integer KIND=0,W=7,TEST=0,parameter [6:0] KEEP=7'h37)(")
    s=change(s,"input wire readable,cmd_ready,settle,drop,last_set,phantom,lost_ack,",
      "input wire data_ready,cmd_ready,settle,drop,last_set,phantom,lost_ack,")
    s=change(s,"input wire [2:0] observer_index,input wire flip,input wire [2:0] line,input wire swap_bank,",
      "input wire [6:0] card_read,input wire [7:0] card_label,input wire flip,input wire [2:0] line,")
    s=s[:s.index("    reg previous_bad=")]+"""    wire [W-1:0] inside_read=raw ^ (flip ? 7'b1<<line:7'b0);
    wire [W-1:0] inside_set,card_set,reading;
    wire readable;
"""+s[s.index("    wire occupied="):]
    s=change(s,"    edge_reader #(.KIND(KIND)) dut(.*);","""    local_row #(.LOCAL(KEEP)) row(.trial_mask(7'b0),.*);
    edge_reader #(.KIND(KIND)) dut(.*);""")
    s=s[:s.index("        previous_bad<=")]+"""        // Only the protected part of an accepted strobe can set a local
        // cell. Missing writes are allowed. The card can report anything.
        if(occupied && (run?settle:last_set) && !drop)raw<=raw|(pending & KEEP);
"""+s[s.index("        if(!run || settle)pending<=0;"):]
    s=s[:s.index("    wire [1:0] recipient_seen;")]+"""    wire [1:0] action=lamp==1?1:lamp==8?2:0;
    wire [1:0] last=|action?action:started;
    wire [6:0] anchor=raw & KEEP & (last==1?7'h0f:7'h71);
    wire thin=|(last) && !(|(anchor & (anchor-1'b1)));
    wire misroute=inside_set!=(program_bit & KEEP) || card_set!=(program_bit & ~KEEP) ||
        |(raw & ~KEEP) || |(reading & KEEP ^ inside_read & KEEP);
"""+s[s.index("    wire no_authority="):]
    s=change(s,"bad_enable || named_bad ||","bad_enable || thin || misroute ||")
    return s[:s.index("        TEST==3 ?")]+"""        TEST==3 ? (lamp[0] && raw==7'h06) :
        TEST==4 ? repeat_start : thin);
endmodule
"""
def prove_one(d,out,files,name,mask,test,induct):
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set KEEP {mask} -set TEST {test} anchor_proof
hierarchy -top anchor_proof
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols grant.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger grant.aig; print_stats; "+("pdr -T 145" if induct else "bmc3 -F 108 -T 65")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=170)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/(name+".txt")).write_text(log)
    frame=None
    if induct:need("Status = 1" in log and "Property proved" in log,(name,log[-480:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(name,log[-480:]))
        frame=int(m[1])
    print(name,"proved" if induct else f"witness {frame}",flush=True)
    return dict(name=name,mask=mask,test=test,frame=frame,aig=sha(d/"grant.aig"),ys=ys,abc=engine)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="permanent-") as wd:
        d=Path(wd);prepare(d,[])
        files=assemble(d)
        files.remove("sealed_ink.sv") # use the same row and reader with monitor-only pins open
        files+=["monitor.sv"]
        (d/"monitor.sv").write_text(model());(out/"monitor.sv").write_text(model())
        rows=[prove_one(d,out,files,*p) for p in TASKS]
        save(out/"proof.json",dict(inputs=pins(d,files),engine=sha(d/"usr/bin/berkeley-abc"),checks=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
