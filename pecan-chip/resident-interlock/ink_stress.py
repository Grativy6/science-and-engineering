"""Test an independently chosen one-bit read error on every clock, including adjacent clocks."""
from ink_prove import *
def stronger():
    for w in (2,3,5):yield w,0,4,0,1,False
    for w in (2,3):yield w,0,3,0,1,False
    yield 5,0,6,0,1,True
    yield 5,0,7,0,1,False
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="ink-hard-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["proof.sv"]
        (d/"proof.sv").write_text(model())
        tests=[run(d,out,files,*params) for params in stronger()]
        save(out/"stress.json",dict(inputs=pins(d,files),abc=sha(d/"usr/bin/berkeley-abc"),tests=tests))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
