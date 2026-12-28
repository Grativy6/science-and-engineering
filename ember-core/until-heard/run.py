from integrate_until import HERE,ends,emit
from pathlib import Path
import sys,tempfile,subprocess as sp,hashlib,json
def run(out):
    out.mkdir()
    for bits in (32,33):
        with tempfile.TemporaryDirectory(prefix="until-heard-") as temp:
            tmp=Path(temp)
            files=emit(bits,tmp/"src")+[HERE/"reader.cpp"]
            meta={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
            (out/f"{bits}.json").write_text(json.dumps(meta,indent=2)+"\n")
            exe=ends.old.build(tmp,bits,"first_light",list(map(str,files)))
            print("compiled",bits,flush=True)
            with (HERE.parent/"last-call"/f"{bits}.txt").open() as inputs,(out/f"{bits}.txt").open("x") as log:
                sp.run([exe],cwd=tmp,stdin=inputs,stdout=log,check=True,timeout=900)
            print((out/f"{bits}.txt").read_text(),flush=True)
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
