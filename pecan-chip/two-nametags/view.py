"""Bind each switch position to the saved hardware checks."""
from pathlib import Path
from hashlib import sha256
import json,gzip,sys,math
L=Path(__file__).resolve().parent
A=L/'records'
F=L.parent/'room-for-ember/records'
import batch,issue
def read(p):return json.loads(p.read_bytes())
def geometry(folder,name,visual):
    d=folder/name;asset=L/('matched' if visual else '')/name
    for f,h in read(d/'pins.json').items():
        p=d/f if (d/f).exists() else asset/f
        assert sha256(p.read_bytes()).hexdigest()==h,(name,p)
    m=read(d/'metrics.json')
    assert m['drc'][-1]==0 and m['hold']>0 and m['setup']>0 and m['util']<60
    assert m['die']==[161000,111520] and m['core']==16493.3184
    assert not (d/'antennas.rpt').stat().st_size and not (d/'drc.rpt').stat().st_size
    for fn in ('route.log','readback.log'):
        t=(d/fn).read_text()
        assert 'VIOLATED' not in t and 'CONNECTED 1' in t
    if visual:
        g=json.loads(gzip.decompress((d/'view.json.gz').read_bytes()))
        assert len(g['pads'])==43
        m['metal']=g['metal']
    return m
def labels():
    s=(A/'exactread.txt').read_text()
    assert s==(A/'read1.txt').read_text()
    fixed=[l.split()[1] for l in s.splitlines() if l.startswith('TAG ')]
    assert fixed==[fixed[0]]*3+[fixed[3]]*3
    supplies=[l.split()[1:] for l in s.splitlines() if l.startswith('BUS ')]
    assert len(supplies)==138
    ids=[q[0] for q in supplies]
    assert ids[:4]==[fixed[0],fixed[3],fixed[0],fixed[0]]
    assert int(ids[0],16)^int(ids[1],16)==1<<127
    assert [int(q[1]) for q in supplies[4:8]]==[1,2,3,4]
    assert all(q[3]=='0' for q in supplies[4:8])
    for i,(val,_,delay,num,t) in enumerate(supplies):
        if 4<=i<8:continue
        assert num=='128' and int(t)==(734 if delay=='1' else 732)
        if 8<=i<136:assert int(val,16)^int(ids[0],16)==1<<(i-8)
    records=read(A/'batches.json')
    for n,name in enumerate(['amber','blue']):
        serial=ids[n]
        assert issue.stamp(serial)==(L/name/'project.sv').read_text()
        rec=records['records'][serial]
        blob=batch.pack(serial,0,records['rows'])
        assert blob.hex()==rec['header']+rec['body'] and sha256(blob).hexdigest()==rec['digest']
    c=(A/'exactcompare.txt').read_text()
    assert c==(A/'compare.txt').read_text() and len(c.splitlines())==12
    for f in ('stories','pins'):
        h=json.loads(gzip.decompress((F/'replay'/(f+'.json.gz')).read_bytes()))['runs']['final']['trace']
        assert c.count(h)==6
    return dict(ids=ids[:2],bits=ids[8:136],batches=records,missing=supplies[4:8])
def build():
    base=read(F/'matched/metrics.json')
    data=labels();models=[]
    for n in ('amber','blue','companion'):
        m=geometry(A/'matched',n,True)
        m['spaced']=geometry(A,n,False)['used']
        m['extra']=round(m['used']-base['used'],6)
        m['left']=round(m['core']*.6-m['used'],6)
        assert m['extra']<882 and m['left']>0
        models.append(m)
    data.update(models=models,base=base)
    s=(L/'tags.in').read_text(encoding='utf8');assert s.count('__DATA__')==1
    return s.replace('__DATA__',json.dumps(data,separators=(',',':'))).encode()
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable checks')
    b=build();p=L/'Two-Nametags.html'
    if sys.argv[1:]==['--write']:
        if p.exists():assert b'<title>Two Nametags' in p.read_bytes()
        p.write_bytes(b)
    assert p.read_bytes()==b
    print('PASS 6 layout bundles, 2 fixed tag traces, 138 bus transactions, 128 changed bits, 2 receipt batch digests, 12 previous-suite replay traces and viewer')
