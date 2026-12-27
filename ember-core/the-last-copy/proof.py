"""Symbolic checks on the real six buffers and their wrap controller."""
from laps import main,call,require,HERE
import shutil

def proof(tmp):
    for f in ("barrier.sv","proof.sv"):shutil.copyfile(HERE/f,tmp/f)
    queries=[
       ("reuse_proof","-verify -tempinduct -seq 2 -maxsteps 6 -prove bad 0","Induction step proven: SUCCESS!"),
       ("reuse_proof","-falsify -seq 24 -set-at 1 reset_n 0 -prove witness 0","model found: FAIL!"),
       ("sweep_proof","-verify -seq 32 -set-at 1 reset_n 0 -prove bad 0","no model found: SUCCESS!")]
    outcomes=[]
    for top,q,goal in queries:
        cmd=("read_verilog -sv barrier.sv proof.sv; prep -top "+top+
             " -flatten; memory_map; async2sync; opt; check -assert; sat "+q)
        out=call(tmp,"yosys","-Q","-p",cmd)
        require(goal in out,out[-900:])
        summary=[s.strip() for s in out.splitlines() if "proven:" in s or "SAT proof finished" in s]
        print("PASS",top,q,summary,flush=True)
        outcomes.append(dict(top=top,query=q,verdict=summary))
    return outcomes

if __name__=="__main__":main(proof)
