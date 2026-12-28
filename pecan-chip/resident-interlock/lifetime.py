"""Boolean reachability using Yosys and ABC PDR. Hardware inputs are sampled."""
from pathlib import Path
import sys,hashlib,subprocess as sp,tempfile,shutil,json,re
HERE=Path(__file__).resolve().parent
DEB=Path(__import__("os").environ.get("PECAN_TOOLS","."))/"logic.deb"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,reason):
    if not ok:raise ValueError(reason)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="resident-pdr-") as wd:
        d=Path(wd)
        files=[HERE.parent/"save-my-seat/seat_reader.sv",HERE.parent/"still-ember/ember_port.sv",HERE.parent/"still-ember/still_ember.sv",HERE/"interlock.sv",HERE/"monitor.sv",HERE/"lifetime.sv"]
        for f in files:shutil.copyfile(f,d/f.name)
        check(sha(DEB)=="647287c7cfe518af90dbfea71316484aa0ca7cdac130450a1a17b9030a118e58","wrong ABC")
        sp.run(["dpkg-deb","-x",DEB,d],check=True)
        text=(d/"interlock.sv").read_text()
        needle="!part_valid && count==4 ? CHECK:PARK"
        check(text.count(needle)==1,"partial control")
        (d/"partial.sv").write_text(text.replace(needle,"!part_valid ? CHECK:PARK"))
        def run(*cmd):
            r=sp.run(cmd,cwd=d,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=60)
            check(not r.returncode,r.stdout[-950:]);return r.stdout
        meta=dict(inputs={f.name:sha(f) for f in files},abc=sha(d/"usr/bin/berkeley-abc"),variants={})
        for name in ("live","partial","intact"):
            define="-DCHECK_LIVE " if name=="live" else ""
            load="partial.sv" if name=="partial" else "interlock.sv"
            script=f"""read_verilog -sv {define}seat_reader.sv ember_port.sv still_ember.sv {load} monitor.sv lifetime.sv
hierarchy -top lifetime
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols circuit.aig"""
            run("yosys","-Q","-T","-p",script)
            log=run("./usr/bin/berkeley-abc","-c","read_aiger circuit.aig; print_stats; pdr -T 35; print_status")
            (out/(name+".txt")).write_text(log)
            print(name,log[-570:],flush=True)
            check(not re.search(r"unknown command|[Ee]rror:|Cannot open",log),name)
            if name=="intact":check("Property proved" in log and "Status = 1" in log,log[-450:])
            else:check("asserted in frame" in log and "Status = 0" in log,log[-450:])
            meta['variants'][name]=dict(script=script,aiger=sha(d/"circuit.aig"))
        (out/"inputs.json").write_text(json.dumps(meta,indent=2)+"\n")
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
