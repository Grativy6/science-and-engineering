"""Compile both fixed register widths and replay the earlier observations."""
import json,sys,tempfile,shutil
from pathlib import Path
from sweep import HERE,fixtures,run,require


def clock(tmp,make_fixtures=True):
    sources=["../three-bits-home/tray.sv","../lending-library/recipes.sv",
        "../tomorrows-peaches/neighbor.sv","gate.sv","clock.cpp","arithmetic.hpp","reader.hpp","corpus.hpp"]
    for src in sources:shutil.copyfile(HERE/src,tmp/Path(src).name)
    if make_fixtures:require(fixtures(tmp)==25644,"shape count")
    output=[]
    for bits in (32,33):
        obj="build"+str(bits)
        result=run(["verilator","--cc","--exe","--build","-j","1","--Mdir",obj,
                    "--top-module","arithmetic_reader","-Wno-fatal",f"-GBITS={bits}","-CFLAGS",
                    f"-std=c++17 -DSIZE_BITS={bits} -fno-jump-tables",
                    *[Path(src).name for src in sources[:5]]],tmp)
        warnings=[x for x in result.splitlines() if x.startswith("%Warning")]
        require(all(w.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for w in warnings),warnings)
        print("prior recipe warnings",len(warnings),flush=True)
        data=json.loads(run([str(tmp/obj/"Varithmetic_reader")],tmp))
        n=data["points"]
        require(data["bits"]==bits and n>75000 and data["queries"]==7*n and data["moves"]==6*n,"coverage")
        require(data["handoff_cuts"]==5*n and data["move_cuts"]==72*((n+127)//128),"interruptions")
        print("PASS",data,flush=True)
        output.append(data)
    return output


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="gate-") as folder:results=clock(Path(folder))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(results,f,indent=1)
