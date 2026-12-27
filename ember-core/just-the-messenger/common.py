"""Shared tool runner. Build products remain in a new temporary directory."""
import sys,subprocess as sp,tempfile,shutil,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PORTS=["../../pecan-chip/save-my-seat/seat_reader.sv","../../pecan-chip/the-last-word/dock_owner.sv","../may-i-ask/ask_port.sv","messenger.sv"]
FULL=PORTS+["../ember_core.sv","../math_unit.sv","../first-layer/row_math.sv",
            "../whole-model/piece_picker.sv","../whole-model/whole_ember.sv","live_mail.sv"]

def need(x,msg):
    if not x:raise ArithmeticError(msg)

def call(tmp,*args):
    r=sp.run(args,cwd=tmp,timeout=265,text=True,stdout=sp.PIPE,stderr=sp.STDOUT)
    if r.returncode:raise RuntimeError(r.stdout[-1800:])
    return r.stdout

def copy(tmp,files):
    for f in files:shutil.copyfile(HERE/f,tmp/Path(f).name)
    return [Path(f).name for f in files]

def frames():
    runs=json.loads((HERE.parent/"this-turn-only/signals.json").read_bytes())["runs"]
    quiet,ask=[r["tokens"] for r in runs]
    need(quiet==[13,0] and ask==list(range(1,13))+[0],"synthetic controls")
    return [quiet,ask]

def main(fn):
    with tempfile.TemporaryDirectory(prefix="mail-isolation-") as t:
        data=fn(Path(t))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:json.dump(data,out,indent=1)
