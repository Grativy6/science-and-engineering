"""Run the two separate hardware ends. The receiver gets sample values and frame timing only."""
from examples import *
from tempfile import TemporaryDirectory
import subprocess as sp,sys,hashlib
def cmd(args,d):
    p=sp.run(args,cwd=d,timeout=480,text=True,capture_output=True)
    if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-650:])
    return p.stdout.splitlines()
def compile_tb(name,d,sources):
    cmd(['iverilog','-g2012','-s','bench_'+name,'-o','sim',*sources,L/'test'/(name+'.sv')],d)
def boot(d,sources,model):
    tests=list(specimens())
    (d/'rows.txt').write_text(''.join(f"{k} {f:036x} {int(v is not None)} {v or 0:032x}\n" for k,(f,v) in enumerate(tests)))
    compile_tb('boot',d,[model,*sources])
    log=cmd(['vvp','sim'],d)
    data=[l for l in log if l.startswith('READ ')]
    assert len(data)==len(tests)
    for i,l in enumerate(data):
        word=tests[i][1]
        assert l==f"READ {i} {25 if word is not None else 0} {word or 0:032x}"
    print('PASS boot',len(tests),'specimens',sum(x!=None for _,x in tests),'valid',hashlib.sha256('\n'.join(data).encode()).hexdigest(),flush=True)
    return [int(l.split()[-1],16) for l in data]

def listen(d,words,sources):
    from fixtures import fixture
    expected,counts=fixture(d,words)
    compile_tb('link',d,sources)
    data=[l for l in cmd(['vvp','sim'],d) if l.startswith('FRAME ')]
    assert data==expected
    print('PASS link',len(data),'frames, rejected, accepted, reset',counts,hashlib.sha256('\n'.join(data).encode()).hexdigest(),flush=True)

def test():
    model=L/'otp_model.sv'
    with TemporaryDirectory() as td:
        d=Path(td)
        words=boot(d,[L/'project.sv'],model)
        listen(d,words,[L/'next_mark.sv',L/'receiver.sv'])
if __name__=='__main__':
    if not __debug__:raise RuntimeError("Use Python with assertions on")
    test()
