"""Clock the direct adapter on translated endpoint, interior and extra cases."""
from pathlib import Path
import json
import struct
import sys
import tempfile
from compact import HERE,require,normalized,compile_profile,encode_body,pack,translate,answer
from catalog import collect
from clock24 import run
import shutil


def clock(tmp):
    paths=["../three-bits-home/tray.sv","../lending-library/recipes.sv",
           "../tomorrows-peaches/neighbor.sv","../the-same-listener/listener.sv",
           "reader56.sv","seven.cpp"]
    for p in paths:shutil.copyfile(HERE/p,tmp/Path(p).name)
    logs=run(tmp,"verilator","--cc","--exe","--build","-j","1","--top-module","reader56",
             "-CFLAGS","-std=c++17","-Wno-fatal",*[Path(p).name for p in paths])
    warnings=[w for w in logs.splitlines() if w.startswith("%Warning")]
    require(all(w.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for w in warnings),warnings)
    print("Library widening warnings",len(warnings),flush=True)
    templates=collect()[0]
    # Independent coverage of inputs that may be unions of multiple old records.
    extra=[]
    for k in range(1,8):
        for w in (1,4,6,7,8,13,18,120,250,255):
            raw={(0,k),(w,k),(w//2,1+k%7)}
            extra.append((compile_profile(raw),raw))
    cases=0
    with (tmp/"direct.bin").open("xb") as f:
        for norm,slots in list(templates.items())+extra:
            body=encode_body(norm)
            span=256-normalized(norm)[2]
            for base in sorted({0,span//2,span-1}):
                n,k=min(slots) if base==0 else max(slots)
                fixture=pack(body,base,base+n,k)
                p=translate(norm,base)
                f.write(fixture.to_bytes(7,"little"))
                f.write(struct.pack("<B7H",span,*[answer(p,q)&65535 for q in range(7)]))
                cases+=1
    data=json.loads(run(tmp,str(tmp/"obj_dir"/"Vreader56")))
    require(data["cases"]==cases and data["answers"]==7*cases and data["moves"]==6*cases,"cases")
    require(data["handoff_cuts"]==cases*5 and data["move_cuts"]==72*((cases+127)//128),"cuts")
    print("PASS reader56",data,flush=True)
    return dict(bench=data,source_templates=len(templates),extra=len(extra))


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="seven-byte-") as wd:
        data=clock(Path(wd))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(data,f,indent=1)
