"""Clock complete generations and require an empty domain at both wraps."""
from pathlib import Path
import json,tempfile,sys,subprocess as sp,shutil
HERE=Path(__file__).resolve().parent
FILES=["../../pecan-chip/save-my-seat/seat_reader.sv","../../pecan-chip/the-last-word/dock_owner.sv","../may-i-ask/ask_port.sv","../this-turn-only/turn_guard.sv","../sixteenth-turn/rolling_turn.sv","barrier.sv","last_copy.sv"]

def require(ok,why):
    if not ok:raise ArithmeticError(why)

def call(tmp,*args):
    r=sp.run(args,cwd=tmp,timeout=260,text=True,stdout=sp.PIPE,stderr=sp.STDOUT)
    if r.returncode:raise RuntimeError(r.stdout[-1600:])
    return r.stdout

def prepare(tmp):
    for path in FILES:shutil.copyfile(HERE/path,tmp/Path(path).name)
    runs=json.loads((HERE.parent/"this-turn-only/signals.json").read_bytes())["runs"]
    ids=runs[1]["tokens"]
    require(ids==list(range(1,13))+[0],"synthetic ASK frame")
    (tmp/"frame.txt").write_text(" ".join(map(str,ids))+"\n",encoding="ascii")
    (tmp/"frame.mem").write_text("".join(f"{n:03x}\n" for n in ids),encoding="ascii")
    return [Path(f).name for f in FILES]

def numbers(out,name):
    return [list(map(int,s.split()[1:])) for s in out.splitlines() if s.startswith(name+" ")]

def test(tmp):
    sources=prepare(tmp)
    shutil.copyfile(HERE/"laps.cpp",tmp/"laps.cpp")
    print(call(tmp,"verilator","--version").strip(),flush=True)
    call(tmp,"verilator","--cc","--exe","--build","-j","2","--top-module","last_copy",
         "-Wno-fatal","-Wno-WIDTH","-CFLAGS","-O3 -std=c++17",*sources,"laps.cpp")
    trace=call(tmp,tmp/"obj_dir/Vlast_copy","frame.txt")
    print(trace,flush=True)
    opens=numbers(trace,"OPEN")
    wraps=numbers(trace,"WRAP")
    result=numbers(trace,"PASS")
    require([row[:2] for row in opens]==[[0,1],[1,2],[2,3]],"opens")
    require([row[:2] for row in wraps]==[[1,983040],[2,1966080]],"cycles")
    require(len(result)==1 and result[0][:4]==[1966081,131070,2,3],"totals")
    return dict(opens=opens,wraps=wraps,counts=result[0])

def main(fn):
    with tempfile.TemporaryDirectory(prefix="last-copy-") as d:
        result=fn(Path(d))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)

if __name__=="__main__":main(test)
