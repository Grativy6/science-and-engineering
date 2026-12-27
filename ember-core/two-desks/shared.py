"""Common temporary setup for isolation checks. Inputs are read-only."""
from pathlib import Path
import subprocess as sp,tempfile,sys,shutil,json
HERE=Path(__file__).resolve().parent
GATE=["../../pecan-chip/save-my-seat/seat_reader.sv","../../pecan-chip/the-last-word/dock_owner.sv","../may-i-ask/ask_port.sv","../just-the-messenger/messenger.sv","two_desks.sv"]
ALL=GATE+["../ember_core.sv","../math_unit.sv","../first-layer/row_math.sv",
          "../whole-model/piece_picker.sv","../whole-model/whole_ember.sv","desk_lab.sv"]
def need(ok,msg):
    if not ok:raise ArithmeticError(msg)

def call(tmp,*args):
    p=sp.run(args,cwd=tmp,timeout=270,text=True,stdout=sp.PIPE,stderr=sp.STDOUT)
    if p.returncode:raise RuntimeError(p.stdout[-1850:])
    return p.stdout

def copy(tmp,files):
    for name in files:shutil.copyfile(HERE/name,tmp/Path(name).name)
    return [Path(x).name for x in files]

def main(run):
    with tempfile.TemporaryDirectory(prefix="two-desks-") as path:
        data=run(Path(path))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(data,f,indent=1)
