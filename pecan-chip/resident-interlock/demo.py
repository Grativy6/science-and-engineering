"""Create local replay panels from two independent simulations."""
from pathlib import Path
import json,tempfile,subprocess as sp,sys
HERE=Path(__file__).resolve().parent

def run():
    with tempfile.TemporaryDirectory(prefix="interlock-demo-") as wd:
        d=Path(wd)
        text=(HERE/"interlock.sv").read_text()
        marker="!part_valid && count==4 ? CHECK:PARK"
        if text.count(marker)!=1:raise ValueError(marker)
        output={}
        for kind in ("regular","shortcut"):
            test=text if kind=="regular" else text.replace(marker,"!part_valid ? CHECK:PARK")
            (d/"build.sv").write_text(test)
            sources=[HERE.parent/"save-my-seat/seat_reader.sv",HERE.parent/"still-ember/ember_port.sv",
                     HERE.parent/"still-ember/still_ember.sv",d/"build.sv",HERE/"demo.sv"]
            sp.run(["iverilog","-g2012","-s","demo","-o","demo",*sources],check=True,cwd=d)
            data=sp.check_output(["vvp","demo"],text=True,cwd=d)
            trials=[[] for _ in range(5)]
            for line in data.splitlines():
                if not line or not line[0].isdigit():continue
                n,t,*row=map(int,line.split())
                if len(row)!=10 or t!=len(trials[n]):raise ValueError(line)
                trials[n].append(row)
            if [len(x) for x in trials]!=[14]*5:raise ValueError("sequence")
            if [x[-1][8] for x in trials]!=[1,int(kind=="shortcut"),0,1,0]:raise ValueError("lamp")
            if trials[1][6][1:3]!=[36,7] or trials[0][6][1:3]!=[36,15]:raise ValueError("missing piece")
            if trials[4][-1][-1]!=1 or trials[3][-1][6]!=113:raise ValueError("swap")
            output[kind]=trials
        for i in (0,2,3,4):
            if output["regular"][i]!=output["shortcut"][i]:raise ValueError("unrelated change")
        return output
if __name__=="__main__":
    data=run()
    arch=Path(__import__("os").environ["PECAN_DATA"])/"lab/interlock-01/demo.json"
    path=HERE/"Break-Before-Make.html"
    s=(HERE/"page.in").read_text(encoding="utf8").replace("__DATA__",json.dumps(data,separators=(",",":")))
    if "--write" in sys.argv:
        with arch.open("x") as f:json.dump(data,f,indent=1);f.write("\n")
        with path.open("x",encoding="utf8",newline="\n") as f:f.write(s)
    if data!=json.loads(arch.read_bytes()) or s!=path.read_text(encoding="utf8"):raise ValueError("viewer")
    print("PASS ten compiled timelines, 140 clock samples")
