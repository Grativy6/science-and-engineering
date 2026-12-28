"""Build a named specialization of the recorded controllers in temporary storage.
Preserve the raw asynchronous owner and physical kill chain. All packet
data including its integrity bit is consumed on the sampling edge only.
"""
from pathlib import Path
from review_sources import HERE,BASE,tap,prepare,execute,sha,save,need
from echo_build import SHIFT
import re,sys
ROOT=SHIFT/"stamp-01"
EXTRA=[HERE/"panel_link.sv",HERE/"stamp.sv"]
def change(s,a,b,n=1):
    need(s.count(a)==n,(a,n,s.count(a)))
    return s.replace(a,b)
def variants(d):
    names=[]
    # Rename five modules. The two G1 references still use the original files.
    for path in ("still_ember.sv","interlock.sv","roles_tap.sv","review.sv"):
        s=(d/path).read_text()
        for name in ("still_ember","home","interlock","roles_tap","review"):
            s=re.sub(r"\b"+name+r"\b","dated_"+name,s)
        if path=="review.sv":
            s=change(s,"input wire clk,main_ok,","input wire sample_ok,\n    input wire clk,main_ok,")
            s=change(s,"qualified=healthy &&","qualified=sample_ok && healthy &&")
            s=change(s,"ok_to_review=reviewing &&","ok_to_review=sample_ok && reviewing &&")
            s=change(s,"wire intact_display=FAULT==5 ? owner_live : intact && acknowledged;",
               """wire intact_display=intact;
    wire report_live=!after_vote || (sample_ok && acknowledged);""")
        else:
            n=2 if path=="still_ember.sv" else 1
            s=change(s,"input wire clk,main_ok,","input wire report_live,\n    input wire clk,main_ok,",n)
            if path=="interlock.sv":
                s=change(s,"protected_side(.clk(clk),","protected_side(.report_live(report_live),.clk(clk),")
            if path=="still_ember.sv":
                # All acknowledgments, including final status, use the
                # existing owner ticket. No combinational async report path.
                s=change(s,"else if(decision) owner_ticket<=0;",
                           "else if(decision || (phase==SEAL && !report_live)) owner_ticket<=0;")
                s=change(s,"live_ticket && owner_ticket;","live_ticket && owner_ticket && report_live;")
                s=change(s,"(!owner_live || !owner_ticket) ?","(!owner_live || !owner_ticket || !report_live) ?")
        name="dated_"+path
        (d/name).write_text(s)
        names.append(name)
    return names
def wrapper(d):
    old=(d/"dated_review.sv").read_text()
    head=old[old.index("module dated_review #"):old.index(");")+2]
    head=change(head,"module dated_review #(parameter integer CLOCKS","module timed_reader #(parameter integer K=1,MODE=0,RAW=0,W=MODE==1?4:K+4,CLOCKS")
    head=change(head,"input wire sample_ok,","input wire [W-1:0] packet,output wire sample_ok,")
    head=change(head,"policy,withdraw,seen,","policy,withdraw,")
    (d/"timed_reader.sv").write_text(head+"""
    wire [5:0] seen;
    stamp_rx #(.K(K),.MODE(MODE),.W(W)) sensor(clk,main_ok,packet,seen,sample_ok);
    generate if(RAW)begin: bypass
        review old(.panel_ok(panel_ok && sample_ok),.*);
    end else begin: sampled
        dated_review controller(.*);
    end endgenerate
endmodule
""")
def generate(d):
    files=tap(d)+[p.name for p in EXTRA]+variants(d)
    wrapper(d)
    return files+["timed_reader.sv"]
def setup(d,more=()):
    prepare(d,BASE+EXTRA+list(more))
    return generate(d)
def pins(d,files):
    return {name:sha(d/name) for name in files}
if __name__=="__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);files=setup(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","timed_reader","-o","reader",*files))
        print(*files)
