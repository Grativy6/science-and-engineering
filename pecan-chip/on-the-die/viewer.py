from pathlib import Path
import json,sys,hashlib
L=Path(__file__).resolve().parent
def page():
    raw=(L/'traces.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='091dba1de8ad9690dcbc9a7a907cbcb05f9b0378f9584c8a538284ade10f3587'
    s=(L/'panel.in').read_text(encoding='utf8')
    assert s.count('__ROWS__')==1
    return s.replace('__ROWS__',json.dumps(json.loads(raw),separators=(',',':'))).encode()
if __name__=='__main__':
    target=L/'On-the-Die.html'
    if '--build' in sys.argv:target.write_bytes(page())
    assert target.read_bytes()==page()
    print('PASS viewer matches the recorded synthetic run')
