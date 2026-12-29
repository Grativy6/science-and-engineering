"""Bind all plate decisions to recorded, checked 33-slot traces."""
from deps import *
from noise import model
from margins import PROFILES
import json
def page():
    records=json.loads((L/'traces.json').read_bytes())
    data=model()
    for p,rows in zip(data['profiles'],records['intervals'],strict=True):
        p['intervals']=rows
        for s in range(4):
            for t in range(4):
                assert min(rows[s][t],key=abs)==p['matrix'][s][t]
    # Portable rounding for tiny variations in native math libraries.
    def compact(v):
        if isinstance(v,float):return float(format(v,'.10g'))
        if isinstance(v,list):return [compact(x) for x in v]
        if isinstance(v,dict):return {k:compact(x) for k,x in v.items()}
        return v
    s=(L/'panel.in').read_text(encoding='utf8')
    assert s.count('__MODEL__')==1
    return s.replace('__MODEL__',json.dumps(compact(data),separators=(',',':'))).encode()
if __name__=='__main__':
    pins()
    p=L/'A-Little-Static.html'
    if '--build' in sys.argv:p.write_bytes(page())
    assert p.read_bytes()==page()
    print('PASS viewer, all 48 signed intervals and three model curves')
