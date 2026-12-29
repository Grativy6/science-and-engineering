"""Run the source checks without a PDK. No build products in the lab."""
from trials import *
import tempfile,hashlib,subprocess as sp
def validate():
    pins()
    with tempfile.TemporaryDirectory() as d:rows,data=emit(Path(d))
    assert json.loads((L/'results.json').read_text())==data
    digest=hashlib.sha256('\n'.join(rows).encode()).hexdigest()
    assert digest=='76800cf06d50da2104d14b0aef62e7a02cd43f27b6e144f2604932a8bdaefffd'
    if (L/'panel.in').is_file():
        from viewer import page
        assert page()==(L/'The-Far-End.html').read_bytes()
    print('PASS earlier sources, 7767 four-way predictions, 66 signature pairs and saved verdicts',flush=True)
    return digest
if __name__=='__main__':
    if sys.argv[1:] not in ([],['--all']):raise ValueError("Use --all to include hardware")
    digest=validate()
    if '--all' in sys.argv:
        for name,required in [('simulate.py',digest),('formal.py','PASS pilot_clean')]:
            s=sp.run([sys.executable,'-B',name],cwd=L,timeout=520,capture_output=True,text=True)
            if s.returncode:raise RuntimeError((s.stdout+s.stderr)[-1100:])
            assert required in s.stdout
            print('PASS',name,flush=True)
