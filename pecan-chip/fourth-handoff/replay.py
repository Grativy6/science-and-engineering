"""Saved-file verification and optional fresh RTL, symbolic and gate replays."""
from pathlib import Path
import gzip,sys,json,hashlib,subprocess as sp,tempfile,shutil,contextlib,io
from material import A,L,validate
import verify as v
import test_link as t
def call(d,cmd):
    s=sp.run(cmd,cwd=d,timeout=500,text=True,capture_output=True)
    if s.returncode:raise RuntimeError((cmd[0],s.stdout[-420:],s.stderr[-370:]))
    return s.stdout
def check():
    if not __debug__:raise RuntimeError("Use Python checks")
    assert validate()==json.loads(gzip.decompress((A/'display.json.gz').read_bytes()))
    if (L/'Fourth-Handoff.html').exists():
        from page import page
        assert page()==(L/'Fourth-Handoff.html').read_bytes()
    for f,n in [(A/'receiver',A/'receiver/mapped.v.gz'),(A/'saved',A/'saved/mapped.v.gz')]:
        info=json.loads((f/'size.json').read_text())
        assert hashlib.sha256(gzip.decompress(n.read_bytes())).hexdigest()==info.get('mapped',info.get('netlist'))
    print('PASS data and hardware records and per-schedule ranks',flush=True)
def live():
    check()
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        call(d,['g++','-O2','-std=c++17',L/'verify_digits.cpp','-o','rank'])
        assert call(d,[d/'rank'])==gzip.decompress((A/'rank-list.txt.gz').read_bytes()).decode()
        assert v.check()==json.loads((L/'ranks.json').read_text())
        assert call(L,[sys.executable,'-B','formal.py'])==(A/'formal.txt').read_text()
        print('PASS independent nibble ranks and three symbolic comparisons with negative controls',flush=True)
        earlier=L.parent/'room-for-ember/records'
        for source,file in [(L/'tall/final.v.gz','unit.v'),(earlier/'replay/models.v.gz','models.v'),(A/'receiver/mapped.v.gz','rx.v'),(L.parent/'anyone-else/records/desk.v.gz','desk.v')]:
            (d/file).write_bytes(gzip.decompress(source.read_bytes()))
        text=io.StringIO()
        with contextlib.redirect_stdout(text):
            reads=t.boot(d,['models.v','unit.v'],L/'otp_model.sv')
            t.listen(d,reads,['models.v','rx.v'])
            t.compile_tb('chorus',d,['models.v','rx.v','desk.v'])
            print(t.cmd(['vvp','sim','+a='+t.render(reads[7]),'+b='+t.render(reads[8])],d)[0])
        assert text.getvalue().strip()==(A/'ports.txt').read_text().split('Testing tall')[1].strip()
        print('PASS replayed routed controller and mapped receiver, including simultaneous control',flush=True)
        call(d,['iverilog','-g2012','-s','tile_tb','-o','sim','models.v',L/'otp_model.sv','unit.v',A/'saved/test.sv'])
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
