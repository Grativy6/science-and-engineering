"""Account for the extra controller alone. Persistent storage and supervisors are external."""
from pathlib import Path
from collections import Counter
import os,tempfile,shutil,subprocess as sp,hashlib,re,json,sys
HOME=Path(__file__).resolve().parent
def count():
    with tempfile.TemporaryDirectory(prefix="heard-cost-") as wd:
        tmp=Path(wd)
        lib=Path(sys.argv[2])
        if hashlib.sha256(lib.read_bytes()).hexdigest()!="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1":raise ValueError("library")
        shutil.copyfile(lib,tmp/"cells.lib")
        shutil.copyfile(HOME/"mailbox.sv",tmp/"mailbox.sv")
        script=f"""read_verilog -sv mailbox.sv
synth -top pecan_mailbox -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe {os.environ.get("ABC","berkeley-abc")} -liberty cells.lib
clean
stat -liberty cells.lib
write_json mapped.json"""
        result=sp.run(["yosys","-Q","-T","-p",script],cwd=tmp,capture_output=True,text=True)
        if result.returncode:raise RuntimeError(result.stdout[-1200:]+result.stderr[-1000:])
        m=json.loads((tmp/"mapped.json").read_bytes())["modules"]["pecan_mailbox"]
        types=Counter(x["type"] for x in m["cells"].values())
        if any(x.startswith("$") for x in types):raise ValueError(types)
        return dict(cells=sum(types.values()),registers=sum(v for c,v in types.items() if c.startswith("DFF")),
            area_um2=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",result.stdout)[1]),types=dict(sorted(types.items())))
if __name__=="__main__":
    row=count()
    with Path(sys.argv[1]).open("x") as f:json.dump(row,f,indent=2);f.write("\n")
    print(row)
