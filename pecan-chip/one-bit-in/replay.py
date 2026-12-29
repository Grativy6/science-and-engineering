from boundary import L,cases
import subprocess as sp,sys,json
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all for hardware checks')
    assert json.loads((L/'cases.json').read_bytes())==cases()
    if (L/'panel.in').exists():
        from viewer import page
        assert page()==(L/'One-Bit-In.html').read_bytes()
    print('PASS 20 scenarios and binding comparisons',flush=True)
    if '--all' in sys.argv:
        for n in ['boundary.py','simulate.py','formal.py']:
            sp.run([sys.executable,'-B',n],cwd=L,timeout=350,check=True)
