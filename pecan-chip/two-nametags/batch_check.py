"""Make one pair of illustrative receipt batches from the exact earlier traces and measured tags."""
NAMES={'amber':'c45a97d0d3a6b17f83cf009ce4b92776','blue':'445a97d0d3a6b17f83cf009ce4b92776'}
from view import A,F,L,sys,gzip,json
from hashlib import sha256
sys.path.insert(0,str(L))
import batch,issue
def reject(f,*args):
    try:f(*args)
    except ValueError:return
    raise AssertionError("expected rejection")
def results():
    names=[x.split()[1] for x in (A/'read1.txt').read_text().splitlines() if x.startswith('TAG ')]
    a,b=NAMES.values()
    assert names==[a]*3+[b]*3
    assert all(issue.stamp(x)==(L/n/'project.sv').read_text() for n,x in NAMES.items())
    assert batch.enroll([a,b])=={bytes.fromhex(a),bytes.fromhex(b)}
    reject(batch.enroll,[a,a]);reject(batch.enroll,[a,a.upper()])
    for x in ('00'*16,'ff'*16,'1'*31,'X'*32):reject(batch.enroll,[x])
    story=json.loads(gzip.decompress((F/'replay/stories.json.gz').read_bytes()))
    s=gzip.decompress((F/'replay/stories.log.gz').read_bytes()).decode()
    samples=[l for l in s.splitlines() if l.startswith("pins ")]
    h=sha256('\n'.join(samples).encode()).hexdigest()
    assert h==story['runs']['final']['trace']
    hits=[l for l in (A/'compare.txt').read_text().splitlines() if 'routed stories' in l]
    assert len(hits)==3 and all(l.endswith(h) for l in hits)
    rows=[]
    for cut in (5,6,28,48,49,50):
        i=story['names'].index('yes/42/'+str(cut));v=[int(l.split()[3],16) for l in samples[77*i+23:77*i+77]]
        rows.append((cut,sum(x>>7 for x in v),*v[50:54]))
    c={uid:0 for uid in batch.enroll([a,b])};rec={}
    for uid in (a,b):
        t=batch.pack(uid,0,rows);digest=sha256(t).hexdigest()
        assert len(t)==66 and c[bytes.fromhex(uid)]==0
        r=batch.accept(t,digest,c)
        assert [e[2] for e in r]==rows
        reject(batch.accept,t,digest,c)
        reject(batch.accept,t[:-1],digest,c)
        reject(batch.read,t[:-1])
        reject(batch.pack,uid,2**64-5,rows)
        assert batch.read(batch.pack(uid,2**64-6,rows))[1]==2**64-6
        assert len(batch.accept(t,digest,{bytes.fromhex(uid):0}))==6 # lost cursor control
        rec[uid]=dict(header=t[:30].hex(),body=t[30:].hex(),digest=digest)
    assert rec[a]['body']==rec[b]['body'] and rec[a]['digest']!=rec[b]['digest']
    return dict(records=rec,rows=rows)
if __name__=='__main__':
    print(json.dumps(results(),indent=2))
