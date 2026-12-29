"""Public, synthetic test replay. No owner profile, key or network calls."""
from frames import *
import tempfile,sys
def paths():
    for line in (L/'rtl.sha256').read_text().splitlines():
        h,name=line.split()
        d=L/'baseline' if (L/'baseline').is_dir() else (L.parents[1]/'ember-core' if name=='math_unit.sv' else L.parent/'at-retirement')
        assert digest((d/name).read_bytes()).hex()==h
def check():
    if not __debug__:raise RuntimeError('Enable assertions')
    paths()
    rom=(L/'firmware/review.bin').read_bytes()
    assert digest(rom).hex()=='b076cb7ca16fbda78eeba840cd3c85be91cff798ac988350e608bdcbc1a76ee4'
    cases=json.loads((L/'traces.json').read_bytes())
    assert len(cases)==len({r['title'] for r in cases})==35
    for r in cases:
        assert r['ok']==(r['code']==OK) and r['first']<=r['ok'] and r['second']==r['spend']==0
    assert {r['title'] for r in cases if r['first']}=={'Fresh review','Counterless pair','Frozen mail'}
    if (L/'panel.in').exists():
        from viewer import page
        assert page()==(L/'On-the-Die.html').read_bytes()
    print('PASS ROM hash, unchanged Ember/PECAN RTL and 35 outcome records',flush=True)
    return rom,cases

def rebuild():
    rom,rows=check()
    with tempfile.TemporaryDirectory(prefix='pecan-rom-') as tmp:
        d=Path(tmp)
        (d/'review.bin').write_bytes(rom)
        result=sp.run(['bash',L/'build.sh',d],cwd=L,text=True,capture_output=True,timeout=280)
        if result.returncode:raise RuntimeError(result.stderr[-730:])
        from test_vectors import samples
        for (name,case,code,review),r in zip(samples(),rows,strict=True):
            out=run(d,case)
            assert name==r['title'] and code==r['code'] and review==r['first']
            assert out[0]==code and out[3:]==[r['ok'],review,0,0],name
        print('PASS 35 new Verilator executions with fresh synthetic credentials',flush=True)
    sp.run([sys.executable,'-B',L/'formal.py'],cwd=L,check=True,timeout=480)
if __name__=='__main__':
    if sys.argv[1:]==['--all']:rebuild()
    elif not sys.argv[1:]:check()
    else:raise ValueError('Use --all for the complete hardware replay')
