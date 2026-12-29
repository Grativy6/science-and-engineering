"""Put the local contact at the registered outlet of the actual two-wire reader."""
from catchup_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import catchup_root as prior
ROOT=prior.ROOT.parent/"atlamp-01"
MODES=("held","old","level","mask")
PORTS="    input wire local_ok,output wire gate_ok,lamp_request,\n"
def assemble(d):
    files=prior.assemble(d)
    (d/"atlamp_gate.sv").write_bytes((HERE/"atlamp_gate.sv").read_bytes())
    # Generate the elaboration unit. Preserve the existing time
    # budget, both health clears and the decision on the same clock.
    for n in ("last_edge.sv","panel_island.sv","gap_reader.sv","catchup_reader.sv"):
        p=d/n;s=text(p)
        s=change(s,"WIDTH=5)(\n","WIDTH=5,CUT=0)(\n"+PORTS)
        if n=="last_edge.sv":
            s=s[s.index("module last_edge"):s.index("    reg a,b;")]+"""    assign lamp_request=release_edge;
    atlamp_gate #(.CUT(CUT)) gate(.valid(run && ref_ok),.arm(reader_step && confirm),
        .window_open(|left),.request(release_edge),.*);
endmodule
"""
        elif n=="panel_island.sv":
            s=change(s,".WIDTH(WIDTH)) outlet",".WIDTH(WIDTH),.CUT(CUT)) outlet")
        elif n=="gap_reader.sv":
            s=change(s,"edge_reader reader(","edge_reader #(.CUT(CUT)) reader(")
        else:
            s=change(s,"module catchup_reader","module atlamp_reader")
            s=change(s,"gap_reader #(.MODE(0)) gate","gap_reader #(.MODE(0),.CUT(CUT)) gate")
        p.write_bytes(s.encode())
    return files+["atlamp_gate.sv"]
