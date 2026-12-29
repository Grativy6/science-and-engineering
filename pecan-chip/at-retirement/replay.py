"""Run the portable experiment in place without modifying the record."""
from assemble import *
from tempfile import TemporaryDirectory
import subprocess as sp,json
def verify():
    generate()
    records=json.loads((L/'traces.json').read_bytes())
    digest=hashlib.sha256(json.dumps(records,sort_keys=True).encode()).hexdigest()
    assert digest=='80954ec152aa44f6e51852db79f1da991f22ce8da5b0fa32ec46de1356720cb3'
    assert len(records)==26 and sum(len(r['trace']) for r in records)==234
    for r in records:
        for i,f in enumerate(r['trace']):
            assert f['request']==f['retire']
            if f['retire']:assert i%6==1 and r['trace'][i-1]['issue'] and not f['store']
    if (L/'panel.in').is_file():
        from viewer import page
        assert page()==(L/'At-Retirement.html').read_bytes()
    print('PASS pinned sources, 26 traces and 234 edges',flush=True)
if __name__=='__main__':
    verify()
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all to include hardware')
    if '--all' in sys.argv:
        for name in ['simulate.py','formal.py']:
            sp.run([sys.executable,'-B',name],cwd=L,check=True,timeout=530)
            print('PASS',name,flush=True)
