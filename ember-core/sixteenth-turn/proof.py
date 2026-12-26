"""Check the representation and the clocked transition across the first wrap."""
from span import prepare,require,run,HERE
from pathlib import Path
import tempfile,shutil,sys,json

def proofs(tmp):
    files=prepare(tmp)
    shutil.copyfile(HERE/"proof.sv",tmp/"proof.sv")
    results=[]
    base="read_verilog -sv "+" ".join(files)+" proof.sv"
    bound=" -seq 32 -set-at 1 reset_n 0"
    for top,query,condition in [
        ("algebra","-verify -prove bad 0","no model found: SUCCESS!"),
        ("seam_bound","-verify -prove bad 0"+bound,"no model found: SUCCESS!"),
        ("seam_bound","-falsify -prove show_card 0"+bound,"model found: FAIL!")]:
        flow=base+"; prep -top "+top+" -flatten; memory_map; async2sync; opt; check -assert; sat "+query
        out=run(tmp,"yosys","-Q","-p",flow,timeout=260)
        require(condition in out,"solver conclusion")
        print("PASS",top,query,flush=True)
        results.append(dict(top=top,query=query,outcome="display reachable" if "falsify" in query else "no counterexample"))
    return results

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="roll-proof-") as t:
        result=proofs(Path(t))
    if len(sys.argv)>1:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)
