"""Build the inspector from actual saved GDS geometry and the matched layout's bus."""
from pathlib import Path
from hashlib import sha256
import json,gzip,sys
L=Path(__file__).resolve().parent
A=L/'records'
P=L.parent/'tiny-tapeout/records'
def packed(f):return gzip.decompress(f.read_bytes())
def read(f):return json.loads(f.read_bytes())
def record(f):return json.loads(packed(A/'replay'/(f+'.json.gz')))
def layout(d,p):
    for n,h in read(d/'pins.json').items():
        src=d/n if (d/n).exists() else p/n
        assert sha256(src.read_bytes()).hexdigest()==h,n
    m=read(d/'metrics.json');g=json.loads(packed(d/'view.json.gz'))
    assert m['drc'][-1]==0 and m['hold']>0 and m['setup']>0 and len(g['pads'])==43 and m["core"]==16493.3184
    return dict(**m,**g)
def scenes():
    proof=record('stories')
    lines=[l for l in packed(A/'replay/stories.log.gz').decode().splitlines() if l.startswith("pins ")]
    pins=packed(A/'replay/scenes.txt.gz').decode().splitlines()
    h=sha256('\n'.join(lines).encode()).hexdigest()
    assert {r['trace'] for r in proof['runs'].values()}=={h}
    assert all(len(set(l.split()[-1].lower())&{'x','z'})==0 for l in lines)
    results={n:[] for n in proof['names']}
    for r,l in zip(pins,lines,strict=True):
        q,t,_,_,cmd,d,mask,w=r.split()
        _,j,k,b=l.split()
        assert j==q and t==k and int(b,16)&int(mask,16)==int(w,16)
        if int(k)<23:continue
        row=results[proof['names'][int(j)]]
        assert len(row)==int(k)-23
        row.append(int(b,16))
    assert len(results)==1020
    for name,v in results.items():
        mode,helper,cut=name.split('/');cut=int(cut);helper=int(helper)
        assert len(v)==54 and v[1]==helper&127
        assert [t for t,o in enumerate(v) if o&128]==[t for t in (5,6) if mode=='yes' and t<cut]
        assert (v[28]&1)==(mode=='yes' and cut>28) and (v[48]&1)==(mode=='yes' and cut>48)
        assert v[51]>>5==v[52]>>5 and (v[50]&3)==v[51]>>5
        assert v[:1]+v[2:]==results[f'{mode}/42/{cut}'][:1]+results[f'{mode}/42/{cut}'][2:]
    return results
def page():
    m=[layout(P/'first',L.parent/'tiny-tapeout/layouts/1x1'),layout(A/'matched',L/'matched'),layout(A/'route',L/'layout')]
    assert (L/'src/project.sv').read_bytes().endswith((L/'resident.sv').read_bytes().rstrip()+b'\n')
    assert len({x["trace"] for f in ('pinmatch','pins') for x in record(f)['runs'].values()})==1
    assert len(record('pins')['names'])==1785
    s=(L/'room.in').read_text(encoding='utf8')
    assert s.count('__DATA__')==1
    return s.replace('__DATA__',json.dumps(dict(models=m,scenes=scenes()),separators=(',',':'))).encode()
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    s=page();p=L/'Room-for-Ember.html'
    if sys.argv[1:]==['--write']:
        if p.exists():assert b'<title>Room for Ember' in p.read_bytes()
        p.write_bytes(s)
    assert p.read_bytes()==s
    print('PASS 3 layout manifests, 43 pins each, 1020 routed stories, exact output bytes, helper pairs, HTML',len(s))
