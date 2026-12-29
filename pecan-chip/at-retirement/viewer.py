from assemble import *
import json
def page():
    generate()
    rec=json.loads((L/'traces.json').read_bytes())
    assert len(rec)==26
    assert hashlib.sha256(json.dumps(rec,sort_keys=True).encode()).hexdigest()=='80954ec152aa44f6e51852db79f1da991f22ce8da5b0fa32ec46de1356720cb3'
    s=(L/'panel.in').read_text(encoding='utf8')
    assert s.count('__TRACES__')==1
    return s.replace('__TRACES__',json.dumps(rec,separators=(',',':'))).encode()
if __name__=='__main__':
    target=L/'At-Retirement.html'
    if '--build' in sys.argv:target.write_bytes(page())
    assert page()==target.read_bytes()
    print('PASS viewer and mapped trace digest')
