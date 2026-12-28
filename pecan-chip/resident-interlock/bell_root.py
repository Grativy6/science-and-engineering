"""Select the isolated hardware reader without importing a model or a question."""
from pathlib import Path
from post_root import HERE,ROOT as PREV,execute,need,change,text,pins,sha,save
from writer_results import emit_rtl
import tempfile
ROOT=PREV.parent/"bell-01"
NAMES=("high","valid","zero","relay","stale","helper","tie")
def assemble(d):
    emit_rtl(d/"port")
    # No text or question logic in the dedicated blink circuit.
    files=sorted("port/"+p.name for p in (d/"port").glob("*.sv") if p.name not in ("question_frame.sv","quiet_port.sv"))
    for n in ("post.sv","bell.sv"):
        (d/n).write_bytes((HERE/n).read_bytes());files.append(n)
    return files
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="bell-") as temp:
        d=Path(temp);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","local_bell","-o","sim",*files))
