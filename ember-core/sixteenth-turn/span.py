"""Replay an issued generation counter's entire lifetime on PECAN."""
import sys,subprocess as sp,tempfile,shutil,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
COMMON=["../../pecan-chip/save-my-seat/seat_reader.sv","../../pecan-chip/the-last-word/dock_owner.sv",
        "../may-i-ask/ask_port.sv","../this-turn-only/turn_guard.sv","rolling_turn.sv"]

def require(ok,what):
    if not ok:raise ArithmeticError(what)

def run(tmp,*command,timeout=180):
    p=sp.run(command,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=timeout)
    if p.returncode:raise RuntimeError(p.stdout[-1600:])
    return p.stdout

def frames():
    runs=json.loads((HERE.parent/"this-turn-only/signals.json").read_bytes())["runs"]
    quiet,ask=[r["tokens"] for r in runs]
    require(quiet==[13,0] and ask==list(range(1,13))+[0],"public test symbols")
    return quiet,ask

def prepare(tmp):
    frame=frames()[1]
    (tmp/"frame.txt").write_text(" ".join(map(str,frame))+"\n",encoding="ascii")
    for p in COMMON:shutil.copyfile(HERE/p,tmp/Path(p).name)
    return [Path(p).name for p in COMMON]

def test(tmp):
    files=prepare(tmp)
    shutil.copyfile(HERE/"span.cpp",tmp/"span.cpp")
    print(run(tmp,"verilator","--version").strip(),flush=True)
    run(tmp,"verilator","--cc","--exe","--build","-j","2","--top-module","rolling_turn",
        "-Wno-fatal","-Wno-WIDTH","-CFLAGS","-std=c++17 -O3",*files,"span.cpp")
    lines=run(tmp,tmp/"obj_dir/Vrolling_turn","frame.txt",timeout=360).splitlines()
    records=[list(map(int,s.split()[1:])) for s in lines if s.startswith("GRANT ")]
    counts=[list(map(int,s.split()[1:])) for s in lines if s.startswith("SPAN ")]
    total=15*65536
    require(len(counts)==1 and counts[0][:5]==[total,65535,total-15,total,total],"coverage")
    require([r[0] for r in records]==list(range(1,33))+[total-1,total],"bookends")
    for n,g,k,w,tag in records:
        require(n==15*g+k and 1<=k<=15 and tag==(g<<21)+0xa20+k,"label")
        require(w==0x1420+2*(15-k if g%2 else k),"direction")
    print("PASS",counts[0],flush=True)
    return dict(counts=counts[0],records=records)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="ember-span-") as folder:
        result=test(Path(folder))
    if len(sys.argv)>1:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)
