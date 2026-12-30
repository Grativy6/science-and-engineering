"""Static, local instrument. No external dependencies or calls."""
from rotation import *
import sys

def page():
    data=analyze()
    data['frames']=json.loads((ROOT/'frames.json').read_bytes())
    data['counts']=analyze_order()
    t=(ROOT/'viewer.in').read_text(encoding='utf8')
    assert t.count('__SCANS__')==1
    return t.replace('__SCANS__',json.dumps(data,separators=(',',':'))).encode()
if __name__=='__main__':
    path=ROOT/'The-Telltale-Pixel.html'
    out=page()
    if sys.argv[1:]==['--build']:
        if path.exists() and b'<title>The Telltale Pixel' not in path.read_bytes():raise ValueError('Unexpected target')
        path.write_bytes(out)
    assert path.read_bytes()==out
    print('PASS offline viewer',len(out))
