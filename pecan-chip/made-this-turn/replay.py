from histories import *
import subprocess as sp
if __name__=='__main__':
    pins()
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all for clocked and symbolic checks')
    assert build()==json.loads((L/'histories.json').read_bytes())
    if (L/'panel.in').exists():
        import viewer
        assert viewer.page()==(L/'Made-This-Turn.html').read_bytes()
    for n in ['histories.py','binding.py']+(['simulate.py','formal.py'] if '--all' in sys.argv else []):
        p=sp.run([sys.executable,'-B',n],cwd=L,text=True,capture_output=True,timeout=520)
        if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-860:])
        print('PASS',n,flush=True)
