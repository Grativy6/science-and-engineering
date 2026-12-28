"""Install a complementary return link on the same panel and final action gate."""
from pilot_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import pilot_root as prior
ROOT=prior.ROOT.parent/"rails-01"
MODES=("live","late","plain")
def widen(s):
    return change(s,"[1:0] wire_out,alarm,scan_phase","[1:0] wire_out,scan_phase,output wire [2:0] alarm")
def shell(d):
    s=widen(prior.shell(d)).replace("pilot_","rails_")
    s=change(s,"STYLE=2","STYLE=0")
    s=change(s,"    wire [1:0] observed=STYLE==3 ? wire_in:{1'b0,wire_in[0]};\n","")
    return change(s,".symbol(observed)",".symbol(wire_in)")
def assemble(d):
    files=prior.gap_root.assemble(d)
    (d/"rails_link.sv").write_bytes((HERE/"rails_link.sv").read_bytes())
    (d/"rails_reader.sv").write_bytes(shell(d).encode())
    return files+["rails_link.sv","rails_reader.sv"]
