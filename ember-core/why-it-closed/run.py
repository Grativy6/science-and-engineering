from integrate_reason import HOME,ends,emit
from pathlib import Path
import sys,subprocess as sp,hashlib,json,tempfile

def run(out):
    out.mkdir()
    for bits in (32,33):
        with tempfile.TemporaryDirectory(prefix="cause-read-") as wd:
            tmp=Path(wd)
            files=emit(bits,tmp/"src")+[HOME/"reader.cpp"]
            (out/f"{bits}.json").write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+"\n")
            exe=ends.old.build(tmp,bits,"first_light",list(map(str,files)))
            print("compiled",bits,flush=True)
            with (HOME.parent/"last-call"/f"{bits}.txt").open() as inputs,(out/f"{bits}.txt").open("x") as log:
                sp.run([exe],cwd=tmp,stdin=inputs,stdout=log,check=True,timeout=900)
            print((out/f"{bits}.txt").read_text(),flush=True)
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
