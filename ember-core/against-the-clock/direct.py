"""Technology mapping of an existing flattened Quarter Turn export."""
from pathlib import Path
import os,sys,subprocess as sp,resource,time
ROOT=Path(__file__).resolve().parent
def lower(job,bits,rate):
    d=job/f"{bits}x{rate}-plain"
    lib=job/"cells.lib"
    abc=os.environ.get("ABC","berkeley-abc")
    code=f"""read_rtlil coarse.il
read_liberty -lib -ignore_miss_func {lib}
techmap -map {ROOT}/arithmetic.v
opt -fast
wreduce
opt -fast
stat
techmap
opt_clean
stat
dfflibmap -liberty {lib}
abc -exe {abc} -script +strash;&get,-n;&nf;&put;buffer;upsize;dnsize;stime,-p -liberty {lib} -constr src/load.constr
clean
check -assert
stat -liberty {lib}
write_verilog -noattr -noexpr -nodec -nohex -simple-lhs direct.v
"""
    (d/"direct.ys").write_text(code)
    t=time.monotonic()
    with (d/"direct.log").open("w") as f:
        sp.run(["yosys","-Q","-s","direct.ys"],cwd=d,stdout=f,stderr=sp.STDOUT,check=True,timeout=2700)
    print("PASS",bits,rate,round(time.monotonic()-t,2))
if __name__=="__main__":
    resource.setrlimit(resource.RLIMIT_AS,(15*1024**3,15*1024**3))
    lower(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
