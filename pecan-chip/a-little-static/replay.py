"""Check the portable experiment and optionally re-run the digital trials."""
from deps import *
from trials import emit
import tempfile,subprocess as sp,json
from noise import model
def check():
    pins()
    data=model()
    with tempfile.TemporaryDirectory() as td:rows,result=emit(Path(td))
    digest=hashlib.sha256('\n'.join(rows).encode()).hexdigest()
    assert digest=='cce9f0fed4435b89625ea46b57b39696ddfe4c1f8485abbe8ac2b00257c45aab'
    result.update(count=len(rows),trace=digest)
    assert result==json.loads((L/'traces.json').read_text())
    for r,s in zip(result['intervals'],data['profiles'],strict=True):
        assert [[min(v,key=abs) for v in row] for row in r]==s['matrix']
    if (L/'panel.in').is_file():
        import viewer
        assert viewer.page()==(L/'A-Little-Static.html').read_bytes()
    print('PASS pinned inputs, 7778 three-way predictions, 48 intervals and 7920 labelings',flush=True)
    return digest
if __name__=='__main__':
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all to include hardware and noise runs')
    digest=check()
    if '--all' in sys.argv:
        for name,expect in [('simulate.py',digest),('formal.py','PASS stream 33 counterexample'),('noise.py','sigma 1.5 of 20000')]:
            r=sp.run([sys.executable,'-B',name],cwd=L,capture_output=True,text=True,timeout=530)
            if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-900:])
            assert expect in r.stdout
            print('PASS',name,flush=True)
