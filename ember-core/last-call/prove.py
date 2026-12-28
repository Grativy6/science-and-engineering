"""One-step SAT proof of the actual register equations, plus two deliberate failures."""
from pathlib import Path
import tempfile,subprocess as sp,sys,json,shutil,hashlib,re,os
HERE=Path(__file__).resolve().parent

def call(d,script):
    run=sp.run(["yosys","-Q","-T","-p",script],cwd=d,text=True,capture_output=True)
    if run.returncode:raise RuntimeError(run.stderr+run.stdout[-1600:])
    return run.stdout

def prove(d,R,variant):
    src=(HERE/"last_call.sv").read_text()
    if variant=="late":
        src=src.replace("!killed_low && !invalid;","!killed_low;")
    if variant=="duplicate":
        src=src.replace("(invalid || issue)) killed_low","invalid) killed_low")
    (d/"input.sv").write_text(src)
    cmd=f"""read_verilog -sv input.sv
chparam -set LAST {R} last_call
hierarchy -top last_call
proc; opt; dffunmap; expose -evert-dff -sep _; clean
write_verilog -noattr exposed.v"""
    call(d,cmd)
    s=(d/"exposed.v").read_text()
    if "always @(" in s or re.search(r"always @\s*\(.*edge",s):raise ValueError("unexpected uncut state")
    constrain=""
    if variant=="late":
        constrain=f"-set age_q {R-1} -set issue 0 -set reset_n 1 -set killed_high_q 0 -set killed_low_q 0 -set current_veto 1 -set rights 127 -set first_rights_q 127"
    elif variant=="duplicate":
        constrain=f"-set age_q {R-1} -set issue 1 -set reset_n 1 -set killed_low_q 0 -set killed_high_q 0 -set current_veto 0 -set rights 127 -set first_rights_q 127"
    src=f"""read_verilog -sv exposed.v obligation.sv
chparam -set LAST {R} obligation
prep -top obligation -flatten
check -assert
sat -prove bad 0 -show-inputs -show bad {constrain}"""
    result=call(d,src)
    msg="no model found: SUCCESS!" if variant=="actual" else "model found: FAIL!"
    if msg not in result:raise ValueError(result[-1250:])
    print(R,variant, next(l for l in result.splitlines() if "SAT proof finished" in l))
    return result[result.index("Solving problem with"):].strip()

def count(d,R,lib):
    shutil.copyfile(HERE/"last_call.sv",d/"guard.sv")
    script=f"""read_verilog -sv guard.sv
chparam -set LAST {R} last_call
synth -top last_call -noabc
dfflibmap -liberty cells.lib
abc -exe {os.environ.get("ABC","berkeley-abc")} -liberty cells.lib
clean; check
stat -liberty cells.lib
write_json mapped.json"""
    log=call(d,script)
    cells=json.loads((d/"mapped.json").read_bytes())["modules"]["last_call"]["cells"]
    from collections import Counter
    counts=Counter(c["type"] for c in cells.values())
    if any(s.startswith("$") for s in counts): raise ValueError(counts)
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    return dict(cells=len(cells),ff=sum(n for k,n in counts.items() if k.startswith("DFF")),area_um2=area,types=dict(sorted(counts.items())))

def main(dest):
    dest.mkdir()
    with tempfile.TemporaryDirectory(prefix="fence-") as tmp:
        d=Path(tmp)
        shutil.copyfile(HERE/"obligation.sv",d/"obligation.sv")
        if len(sys.argv)>2:
            lib=Path(sys.argv[2])
            if hashlib.sha256(lib.read_bytes()).hexdigest()!="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1":raise ValueError("wrong liberty")
            shutil.copyfile(lib,d/"cells.lib")
        for R in (865,852):
            for v in ("actual","late","duplicate"):
                text=prove(d,R,v)
                (dest/f"{R}-{v}.txt").write_text(text+"\n")
            if len(sys.argv)>2:
                row=count(d,R,lib)
                print(R,row)
                (dest/f"{R}-area.json").write_text(json.dumps(row,indent=2)+"\n")
if __name__=="__main__":main(Path(sys.argv[1]))
