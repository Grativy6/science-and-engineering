"""Compose the permission witness with the existing private writer proof."""
from post_root import *
import re
from echo_build import prepare
def integrate():
    s=text(HERE/"writer_proof.sv")
    for old,new in (
        ("module writer_proof #(parameter integer CONTROL=0,TEST=0)(", """module post_proof #(parameter integer MODE=0,TEST=0)(
    input wire arm_key,notice,reported_notice,other_notice,
    input wire [1:0] source,target,report,deny,other_report,"""),
        ("writer_port #(.CONTROL(CONTROL)) primary_reader(.*);","""wire [1:0] ticket,ticket2;
    wire [2:0] situation,situation2;
    post_writer #(.MODE(MODE)) primary_reader(.*);"""),
        ("writer_port second_reader(","""post_writer #(.STYLE(1)) second_reader(.ticket(ticket2),.situation(situation2),
        .report(other_report),.reported_notice(other_notice),"""),
        ("wire same_pins={","wire same_pins=ticket==ticket2 && situation==situation2 && {"),
        ("    reg [13:0] progress;",text(HERE/"post_history.svh")+"\n    reg [13:0] progress;"),
        ("wire admissible=exact &&","wire admissible=has_owner && exact &&"),
        ("wire checked=certified &&","wire checked=has_owner && certified &&"),
        ("wire bad=bad_start ||","wire bad=(|show && !has_owner && |ticket && (accepted!=leased)) || bad_start ||"),
    ):s=change(s,old,new)
    return s[:s.index("    assign violation=")]+"""    assign violation=!init?0:TEST==0 ? bad :
        TEST==1 ? (!same_pins || !draft_ok) :
        TEST==2 ? (|effects && !e2 && !certified) :
        TEST==3 ? (match_card && !submit_cue && !has_owner && before_valid) :
        TEST==4 ? effects[1]:effects[4];
endmodule
""".replace("before_valid","owner_live && bound && panel_ok && |leased && !turn && !set_map && !button && journal==19'h01401")
def tasks():
    for t in range(3):yield "post_clock",0,t,t<2
    for t in (0,1,3,4,5):yield "post_proof",0,t,t<2
    for mode in range(1,9):yield "post_proof",mode,2,False
def sources(d):
    files=assemble(d)
    (d/"paired.sv").write_bytes(integrate().encode())
    (d/"clock.sv").write_bytes((HERE/"post_clock.sv").read_bytes())
    return files+["paired.sv","clock.sv"]
def run(d,files,out,top,mode,t,prove):
    key=f"{top}-{mode}-{t}"
    clock=top=="post_clock"
    args=("-formal" if clock else "")+" "+" ".join(["post.sv","clock.sv"] if clock else files[:-1])
    params="" if clock else f"-set MODE {mode} "
    ys=f"""read_verilog -sv {args}
chparam {params}-set TEST {t} {top}
hierarchy -top {top}
proc; flatten; opt; memory; opt; check -assert
{'clk2fflogic' if clock else 'async2sync'}; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols case.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger case.aig; print_stats; "+("pdr -T 48" if prove else "bmc3 -F 90 -T 26")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=57)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/(key+".txt")).write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(key,log[-470:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",log)
        need(m and "Status = 0" in log,(key,log[-460:]))
        frame=int(m[1])
    print(key,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=key,frame=frame,ys=ys,engine=engine,aiger=sha(d/"case.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="post-proof-") as wd:
        d=Path(wd);prepare(d,[]);files=sources(d)
        (out/"integrated.sv").write_bytes((d/"paired.sv").read_bytes())
        rows=[run(d,files,out,*params) for params in tasks()]
        save(out/"proof.json",dict(checks=rows,inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
