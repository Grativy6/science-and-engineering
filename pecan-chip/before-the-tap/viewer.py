"""Embed the actual raster bits. Readable transcripts are decoded from them."""
from pathlib import Path
import json,sys,hashlib
from font import glyphs,unpack_display
L=Path(__file__).resolve().parent
def text_rows(bits):
    lookup={v:k for k,v in glyphs().items()}
    s=''.join(format(i,'08b') for i in bits)
    s=unpack_display(s)
    letters=[]
    for y in range(16):
        row=''
        for x in range(32):
            start=y*1536+x*6
            word=bytes(int(s[start+i*192:start+i*192+5],2) for i in range(8))
            row+=lookup[word]
        letters.append(row.rstrip())
    return letters
def page():
    data=json.loads((L/'evidence.json').read_text())
    data['words']={}
    for k,v in data['frames'].items():
        raster=bytes.fromhex(v)
        assert len(raster)==3072 and hashlib.sha256(raster).hexdigest()==k
        data['words'][k]=text_rows(raster)
    for item in data['traces']:
        if item['frame']:assert data['words'][item['frameHash']][6]=='TURN '+str(item['turn'])
    body=(L/'panel.in').read_text(encoding='utf8')
    assert body.count('__DATA__')==1
    return body.replace('__DATA__',json.dumps(data,separators=(',',':'))).encode()
if __name__=='__main__':
    p=L/'Before-the-Tap.html'
    if '--build' in sys.argv:p.write_bytes(page())
    assert p.read_bytes()==page()
    print('PASS 3 exact rasters and 32 cases')
