"""Compile both unmodified and protected two-edge readers with the same test driver."""
from integrate import emit,HERE,ends
import hashlib, subprocess as sp,json,sys,tempfile,time
from pathlib import Path

def run(dest):
    dest.mkdir()
    for guarded in (0,1):
        for bits in (32,33):
            label=f"{bits}-"+("protected" if guarded else "original")
            start=time.monotonic()
            with tempfile.TemporaryDirectory(prefix="last-call-") as td:
                tmp=Path(td)
                files=emit(bits,tmp/"src",guarded)
                src=files+[HERE/"bench.cpp"]
                ids={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in src}
                (dest/(label+".json")).write_text(json.dumps(ids,indent=2)+"\n")
                exe=ends.old.build(tmp,bits,"first_light",list(map(str,src)),("-CFLAGS",f"-DGUARDED={guarded}",))
                print(label,"compiled after",round(time.monotonic()-start,1),"s",flush=True)
                with (HERE/f"{bits}.txt").open() as data,(dest/(label+".txt")).open("x") as out:
                    sp.run([exe],stdin=data,stdout=out,cwd=tmp,check=True,timeout=1200)
                print(label,"passed",round(time.monotonic()-start,1),"s",flush=True)
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
