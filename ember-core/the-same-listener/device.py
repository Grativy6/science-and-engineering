"""Build the reader in scratch space and clock the complete old-state fixture."""
import json
from pathlib import Path
import shutil
import struct
import subprocess as sp
import sys
import tempfile
from profiles import HERE, WORDS, HOLD, histories, positions, native, compile_profile, record, require


def run(tmp,*cmd):
    r=sp.run(cmd,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=410)
    if r.returncode:raise RuntimeError(r.stdout[-1900:])
    return r.stdout


def compile_trial(tmp):
    files=["../three-bits-home/tray.sv","../lending-library/recipes.sv",
           "../tomorrows-peaches/neighbor.sv","listener.sv","fixture.sv","bench.cpp"]
    for f in files:shutil.copyfile(HERE/f,tmp/Path(f).name)
    logs=run(tmp,"verilator","--cc","--exe","--build","-j","1","--top-module","fixture",
             "-CFLAGS","-std=c++17","-Wno-fatal",*[Path(f).name for f in files])
    warnings=[s for s in logs.splitlines() if s.startswith("%Warning")]
    require(all(w.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for w in warnings),warnings)
    print("Library widening warnings",len(warnings),flush=True)


def experiment(tmp):
    compile_trial(tmp)
    adoptions=narrow=0
    with (tmp/"inputs.bin").open("xb") as f:
        for family,i,s in histories():
            cells=positions(s)
            profile=compile_profile(cells)
            compact=native(profile)
            actuals=sorted(7*n+k-1 for n,k in cells)
            expected=[]
            for q in range(7):
                values={WORDS[u][q] for u in actuals}
                expected.append(next(iter(values)) if len(values)==1 else HOLD)
            n,k=divmod(actuals[0],7)
            f.write(record(profile,n,k+1).to_bytes(16,"little"))
            f.write(struct.pack("<9H",int(compact),*[w&65535 for w in expected],len(actuals)))
            f.write(struct.pack(f"<{len(actuals)}H",*actuals))
            adoptions+=len(actuals)
            if compact:narrow+=len(actuals)
    print("Generated old-state fixtures",adoptions,narrow,flush=True)
    result=json.loads(run(tmp,str(tmp/"obj_dir"/"Vfixture")))
    require(result["imports"]==adoptions and result["native_trials"]==narrow==2*result["native"],"membership")
    require(result["profiles"]==115010 and result["native"]==6007,"sets")
    require(result["cutovers"]==5*result["profiles"] and result["move_cuts"]==72,"interruptions")
    require(result["aborts"]==15 and result["query_withdrawals"]==180,"owner checks")
    print("PASS reader, native transfer, controls and reboots",result,flush=True)
    return result


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="same-listener-") as d:
        out=experiment(Path(d))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(out,f,indent=1)
