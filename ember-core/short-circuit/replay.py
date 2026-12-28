"""Use the frozen Quarter Turn drivers with the new two-edge exports only."""
import runpy,sys,json,tempfile
from pathlib import Path
import quick,narrow
from narrow import quarter, Q, need

def test(name,candidate):
    make=quarter.sources
    original=quarter.run_all
    def source(bits,folder,rate,joint=True,cut=0):
        files=make(bits,folder,rate,joint,cut)
        if rate!=2:return files  # rate 4 is the unmodified trace comparator
        for f in files:
            if f.suffix==".sv":
                s=quarter.read(f)
                t=candidate.transform(f.name,s)
                if s!=t:f.write_text(t,encoding="utf8")
        return files
    def run(fn):
        if name=="control":return original(fn)
        with tempfile.TemporaryDirectory(prefix="short-") as d:
            rows=[fn(Path(d)/str(bits),bits,2) for bits in (32,33)]
        need(len(sys.argv)==2,"expected output")
        with Path(sys.argv[1]).open("x") as f:json.dump(rows,f,indent=1)
    quarter.sources=source
    quarter.run_all=run
    runpy.run_path(str(Q/(name+".py")),run_name="__main__")

if __name__=="__main__":
    version=sys.argv.pop(1)
    name=sys.argv.pop(1)
    need(name in ("bench","order","witness","damage","control"),name)
    test(name,{"quick":quick,"narrow":narrow}[version])
