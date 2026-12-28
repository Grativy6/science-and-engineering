"""Finite and symbolic checks. Needs iverilog, vvp, yosys, ABC and the pinned library."""
from integrate_reason import slot,HOME
from pathlib import Path
import tempfile,subprocess as sp,json,hashlib,shutil,re,sys,os
from collections import Counter
def need(v,msg):
    if not v:raise ValueError(msg)
def main(dest):
    dest.mkdir()
    with tempfile.TemporaryDirectory(prefix="receipt-") as td:
        d=Path(td)
        slot(d)
        for k in ("check.sv","proof.sv"):shutil.copyfile(HOME/k,d/k)
        def call(*args):
            r=sp.run(args,cwd=d,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=150)
            if r.returncode:raise RuntimeError(r.stdout[-1100:])
            return r.stdout
        call("iverilog","-g2012","-s","test","-o","unit","check.sv","slot.sv","receipt.sv","mailbox.sv")
        check=call("vvp","unit")
        print(check,flush=True)
        need(check.splitlines()[:2]==["cold 3327 62208 1","cleanup 2048"],"cold coverage")
        (dest/"cold.txt").write_text(check)
        cmd="""read_verilog -sv receipt.sv proof.sv
prep -top property_check -flatten
async2sync; opt; check -assert
sat -seq 1 -prove bad 0 -show-inputs -show bad"""
        def sat(s):
            log=call("yosys","-Q","-T","-p",s)
            return log[log.index("Solving problem with"):]
        log=sat(cmd)
        need("no model found: SUCCESS!" in log,"code property")
        (dest/"proof.txt").write_text(log)
        # Control: resuming from volatile state instead of the surviving lane.
        src=(d/"receipt.sv").read_text()
        wrong=src.replace("a==0 ? (4'b0001 << observed) : lane","4'b1000")
        need(src!=wrong,"mutation")
        (d/"wrong.sv").write_text(wrong)
        failed=sat(cmd.replace("receipt.sv","wrong.sv")+" -set original 0 -set installed 1 -set more 255 -set erase 0")
        need("model found: FAIL!" in failed,"control")
        (dest/"control.txt").write_text(failed)
        if len(sys.argv)<3:return
        lib=Path(sys.argv[2])
        need(hashlib.sha256(lib.read_bytes()).hexdigest()=="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1","library")
        shutil.copyfile(lib,d/"cells.lib")
        log=call("yosys","-Q","-T","-p",f"""read_verilog -sv mailbox.sv receipt.sv slot.sv
synth -top reason_slot -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe {os.environ.get("ABC","berkeley-abc")} -liberty cells.lib
clean; stat -liberty cells.lib
write_json map.json""")
        types=Counter(c["type"] for c in json.loads((d/"map.json").read_bytes())["modules"]["reason_slot"]["cells"].values())
        need(not any(t.startswith("$") for t in types),"unmapped gates")
        cost=dict(cells=sum(types.values()),registers=sum(v for k,v in types.items() if k.startswith("DFF")),
                  area_um2=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]),types=dict(sorted(types.items())))
        print("PASS SAT check + failing control",cost)
        (dest/"mapping.json").write_text(json.dumps(cost,indent=2)+"\n")
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
