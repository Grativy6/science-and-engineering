"""Digital interlock checks with a licensed, local engineering toolchain."""
from pathlib import Path
import sys,json,hashlib,shutil,subprocess as sp,tempfile,re
from collections import Counter
HOME=Path(__file__).resolve().parent
CACHE=Path(__import__("os").environ.get("PECAN_TOOLS","."))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main(out):
    out.mkdir()
    files=[HOME.parent/"save-my-seat/seat_reader.sv",HOME.parent/"still-ember/ember_port.sv",
           HOME.parent/"still-ember/still_ember.sv",HOME/"interlock.sv",HOME/"test.sv",HOME/"monitor.sv"]
    with tempfile.TemporaryDirectory(prefix="interlock-") as wd:
        d=Path(wd)
        for f in files:shutil.copyfile(f,d/f.name)
        def run(*args):
            ret=sp.run(args,cwd=d,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=90)
            if ret.returncode:raise RuntimeError(ret.stdout[-1150:])
            return ret.stdout
        def yosys(code):return run("yosys","-Q","-T","-p",code)
        run("iverilog","-g2012","-s","test","-o","chip",*[p.name for p in files[:-1]])
        sim=run("vvp","chip")
        print(sim,flush=True)
        need("PASS" in sim and "image_cases 4096 enrolled 16 starts 2" in sim,"fixture results")
        (out/"tests.txt").write_text(sim)
        inputs="read_verilog -sv seat_reader.sv ember_port.sv still_ember.sv interlock.sv\n"
        # Only G1 may be addressed, with valid or invalid durable readback.
        # The tag itself and the loan, change and loader pins remain free.
        src=(d/"monitor.sv").read_text()
        src=src.replace("input wire [15:0] word_q","input wire spent").replace(
            "    interlock gate(.*);","    wire [15:0] word_q=spent?16'h1402:16'h1401;\n    interlock gate(.*);")
        (d/"g1.sv").write_text(src)
        stages=inputs+"read_verilog -sv g1.sv\nprep -top monitor -flatten\nasync2sync; opt; check -assert\n"
        opts="sat -seq 18 -set-init-zero -set-at 1 main_ok 0 -show-inputs -show-outputs"
        def test(s,key,phrase):
            log=yosys(s)
            t=log[log.index("Solving problem with"):]
            (out/(key+".txt")).write_text(t)
            need(phrase in t,(key,t[-950:]))
            print(key,phrase,flush=True)
        test(stages+opts+" -prove bad 0","correct","no model found: SUCCESS!")
        test(stages+opts+" -set-at 18 blink 1","live","model found:")
        sentinel="!part_valid && count==4 ? CHECK:PARK"
        text=(d/"interlock.sv").read_text()
        need(text.count(sentinel)==1,"incomplete-load control")
        (d/"shortcut.sv").write_text(text.replace(sentinel,"!part_valid ? CHECK:PARK"))
        test(stages.replace(" interlock.sv"," shortcut.sv")+opts+" -prove bad 0","partial","model found: FAIL!")
        for file,pin in [("cells.lib","8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"),("logic.deb","647287c7cfe518af90dbfea71316484aa0ca7cdac130450a1a17b9030a118e58")]:
            need(sha(CACHE/file)==pin,file)
        run("dpkg-deb","-x",CACHE/"logic.deb",d)
        shutil.copyfile(CACHE/"cells.lib",d/"cells.lib")
        costs={}
        for mod in ("home","interlock"):
            log=yosys(inputs+f"""synth -top {mod} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json""")
            cells=json.loads((d/"mapped.json").read_bytes())["modules"][mod]["cells"]
            kinds=Counter(x['type'] for x in cells.values())
            need(not any(t.startswith("$") for t in kinds),kinds)
            costs[mod]=dict(cells=sum(kinds.values()),registers=sum(v for k,v in kinds.items() if k.startswith("DFF")),area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]))
        print(costs,flush=True)
        (out/"build.json").write_text(json.dumps(dict(inputs={f.name:sha(f) for f in files},costs=costs),indent=2)+"\n")
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
