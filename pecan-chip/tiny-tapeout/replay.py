"""Run saved pin traffic on the exact eight source or gate builds. No PDK needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
import gzip,json
from viewer import page,HERE,LAB

def require(x,why):
    if not x:raise RuntimeError(why)

def read(name):return gzip.decompress((HERE/(name+".gz")).read_bytes())

def test(d,large,builds):
    directory="stationcheck" if large else "replay"
    r=json.loads((HERE/directory/"report.json").read_text())
    if not large:r=r["runs"]
    bench="bank_test" if large else "tile_tb"
    seq="bank.txt" if large else "stimulus.txt"
    (d/"test.sv").write_bytes(((HERE/"stationcheck/bench.sv") if large else (LAB/"test/tile_tb.sv")).read_bytes())
    (d/seq).write_bytes(read(directory+"/"+seq) if large else (LAB/"test"/seq).read_bytes())
    for key,source in builds.items():
        content=read(source)
        require(sha256(content).hexdigest()==r[key]["net" if large else "netlist"],source)
        (d/"unit.sv").write_bytes(content)
        dep=[] if source.endswith("project.sv") else ["cells.v"]
        run(["iverilog","-g2012","-s",bench,"-o","unit.vvp",*dep,"unit.sv","test.sv"],cwd=d,check=True,timeout=120)
        log=run(["vvp","unit.vvp"],cwd=d,check=True,timeout=120,capture_output=True,text=True).stdout.splitlines()
        prefix="response " if large else "pins "
        trace=[s for s in log if s.startswith(prefix)]
        require(("PASS 13701" if large else "PASS 36666 cycles 5856 full-byte checks") in log,source)
        require(len(trace)==(504 if large else 36666),source)
        require(sha256("\n".join(trace).encode()).hexdigest()==r[key]["digest" if large else "hash"],source)
        print("PASS",source,len(trace),prefix.strip(),"records")

if __name__=="__main__":
    if not __debug__:raise RuntimeError("Run with assertions enabled")
    require(page().encode()==(LAB/"One-Tile.html").read_bytes(),"page drift")
    import sys
    if sys.argv[1:] not in ([],["--all"]): raise SystemExit("Use --all to recompile eight designs")
    if not sys.argv[1:]:
        print("PASS saved viewer and records. Use --all for Icarus replay.")
        sys.exit(0)
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"cells.v").write_bytes(read("replay/models.v"))
        test(d,False,dict(source="first/project.sv",buffer="second/project.sv",logic="replay/serial.v",
                          layout="first/final.v",larger="second/final.v"))
        test(d,True,dict(rtl="eco3/project.sv",cells="stationcheck/mapped.v",eco3="eco3/final.v"))
