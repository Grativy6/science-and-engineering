"""Delay only the very short deassertion path at the armed flag."""
from pathlib import Path
import re,sys,json,hashlib

def check(ok,msg):
    if not ok:raise ValueError(msg)


def build(root,bits,rate):
    p=root/f"{bits}x{rate}-plain"
    initial=(p/"tuned.v").read_text()
    pins=list(re.finditer(r"(?m)^  DFFR_X1 (\w+) \(\n(?:    \..*\n){2}    \.Q\(armed\),\n    \.QN\(.*\),\n    \.RN\(([^)]+)\)\n  \);",initial))
    check(len(pins)==1,"one armed endpoint")
    m=pins[0]
    check(m[2].strip()==r"\gate.reset_n" and "pad_armed" not in initial,m[0])
    net=m[2]
    count=6
    gates=[];declarations=[]
    for i in range(count):
        new=f"pad_armed{i}"
        declarations.append("  wire "+new+";\n")
        gates.append(f"  BUF_X1 pad_armed_buf{i} (.A({net}), .Z({new}));\n")
        net=new
    data=initial[:m.start(2)]+net+initial[m.end(2):]
    out=data.replace("  wire ","".join(declarations)+"  wire ",1).replace("endmodule","".join(gates)+"endmodule")
    restore=out.replace("".join(gates),"").replace("".join(declarations),"").replace(".RN("+net+")",".RN("+m[2]+")")
    check(restore==initial,"edit outside one chain")
    (p/"buffered.v").write_text(out)
    (p/"pad.json").write_text(json.dumps(dict(armed=m[1],added=count,net="gate.reset_n",hash=hashlib.sha256(out.encode()).hexdigest())))
    print("PASS",bits,rate,m[1],count,"buffers")
if __name__=="__main__":
    build(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
