"""Build exactly the detector belonging to the original protected port."""
from pathlib import Path
from job_root import HERE,ROOT as PRIOR,setup as inherited,emit as source,sha,pins,change,execute,save,need
import re,tempfile,sys
ROOT=PRIOR.parent/"frame-01"
CORE=HERE.parents[1]/"ember-core"
EVIDENCE=CORE/"whole-model"/"signals.json"
ASK=CORE/"may-i-ask/ask_port.sv"
def assemble(d,files):
    original=ASK.read_text(encoding="utf8")
    a=re.search(r"module question_frame\(.*?endmodule",original,re.S)[0]
    (d/"question_frame.sv").write_text(a+"\n")
    (d/"writer_port.sv").write_bytes((HERE/"writer_port.sv").read_bytes())
    return files+["question_frame.sv","writer_port.sv"]
def setup(d,extra=()):return assemble(d,inherited(d,extra))
def emit(d):return assemble(d,source(d))
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);files=setup(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","writer_port","-o","sim",*files))
