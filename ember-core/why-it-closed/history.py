"""Replay identical prefixes and vary only the final event and cut mask."""
from integrate_reason import HOME,emit,ends
from pathlib import Path
import sys,subprocess as sp,tempfile
def compare(d):
    d.mkdir()
    for bits in (32,33):
        with tempfile.TemporaryDirectory(prefix="same-past-") as td:
            tmp=Path(td)
            files=emit(bits,tmp/"src")
            source=(HOME/"reader.cpp").read_text()
            if source.count("int main(){")!=1:raise ValueError("driver changed")
            code=tmp/"src"/"prior.cpp"
            code.write_text(source.split("int main(){")[0]+(HOME/"history.cpp").read_text())
            exe=ends.old.build(tmp,bits,"first_light",list(map(str,files+[code])))
            with (d/f"{bits}.txt").open("x") as f:sp.run([exe],cwd=tmp,stdout=f,check=True,timeout=180)
if __name__=="__main__":compare(Path(sys.argv[1]).resolve())
