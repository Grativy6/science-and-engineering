"""Audit saved results. With --all, also replay all four suites independently of scratch."""
from pathlib import Path
import sys,gzip,contextlib,hashlib,json,io,subprocess as sp,tempfile
L=Path(__file__).resolve().parent
A=L/'records'
sys.path.insert(0,str(L))
import test_link as t
import verify
def check():
    if not __debug__:raise RuntimeError("Enable assertions")
    assert verify.verify()==json.loads((L/'checks.json').read_bytes())
    assert hashlib.sha256((L/'project.sv').read_bytes()).hexdigest()==(A/'project.sha256').read_text().strip()
    for name,h in json.loads((A/'tall/hashes.json').read_bytes()).items():
        p=A/'tall'/name
        if not p.is_file():p=L/'tall'/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,name
    for d in (A/'receiver',A/'saved'):
        meta=json.loads((d/'size.json').read_bytes())
        assert hashlib.sha256(gzip.decompress((d/'mapped.v.gz').read_bytes())).hexdigest()==meta.get('mapped',meta.get('netlist'))
        for n,h in meta.get('sources',{}).items():
            assert hashlib.sha256((L/n).read_bytes()).hexdigest()==h
    records=json.loads((A/'saved/tall.json').read_bytes())
    assert len(records)==550 and records==[f'{v or 0:032x}' for _,v in t.specimens()]
    assert (A/'updated-rtl.txt').read_text().strip()==(A/'updated-ports.txt').read_text().split('Testing tall')[1].strip()
    print('PASS both alphabets, masks, summaries, saved 550 outputs, route hashes, both mapped netlists',flush=True)

def live():
    check()
    def call(d,cmd):
        r=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=230)
        if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-1050:])
        return r.stdout
    for name,log,flags in [('verify.py','verify.txt',['--all']),('test_link.py','updated-rtl.txt',[]),('formal.py','formal.txt',[])]:
        assert call(L,[sys.executable,'-B',name,*flags])==(A/log).read_text()
        print('PASS',name,flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        earlier=L.parent/'room-for-ember/records'
        model=L/'otp_model.sv'
        for f,name in [(L/'tall/final.v.gz','unit.v'),(earlier/'replay/models.v.gz','models.v'),(A/'receiver/mapped.v.gz','rx.v')]:
            (d/name).write_bytes(gzip.decompress(f.read_bytes()))
        text=io.StringIO()
        with contextlib.redirect_stdout(text):
            words=t.boot(d,['models.v','unit.v'],model)
            t.listen(d,words,['models.v','rx.v'])
        assert text.getvalue()==(A/'updated-rtl.txt').read_text()
        print('PASS routed sender, mapped receiver and torn control',flush=True)
        call(d,['iverilog','-g2012','-s','tile_tb','-o','sim','models.v',model,'unit.v',A/'saved/test.sv'])
        for f in ('pins','stories'):
            vec=(L.parent/'room-for-ember/test/stimulus.txt').read_bytes() if f=='pins' else gzip.decompress((earlier/'replay/scenes.txt.gz').read_bytes())
            (d/'stimulus.txt').write_bytes(vec)
            out=call(d,['vvp','sim'])
            rows=lambda x:[s for s in x.splitlines() if s.startswith('pins ')]
            assert rows(out)==rows(gzip.decompress((earlier/'replay'/(f+'.log.gz')).read_bytes()).decode())
            print('PASS earlier',f,len(rows(out)),flush=True)
if __name__=='__main__':
    if sys.argv[1:]==['--all']:live()
    elif sys.argv[1:]:raise ValueError('use --all for full replay')
    else:check()
