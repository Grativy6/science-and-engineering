"""Bind all schedules to the independent nibble checker and actual gate-level receiver trace digest."""
from pathlib import Path
import sys,gzip,json,hashlib
from functools import lru_cache
L=Path(__file__).resolve().parent;A=L/'records'
sys.path.insert(0,str(L))
import examples as e,verify as v
def read(p):return json.loads(p.read_bytes())
def validate():
    summary=read(L/'ranks.json')
    arm=read(A/'tall/metrics.json')
    for k,h in read(A/'tall/hashes.json').items():
        p=A/'tall'/k if (A/'tall'/k).is_file() else L/'tall'/k
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,k
    assert hashlib.sha256((L/'project.sv').read_bytes()).hexdigest()==(A/'project.sha256').read_text().strip()
    data=gzip.decompress((A/'rank-list.txt.gz').read_bytes()).decode().splitlines()
    c={int(i):(4*int(x),4*int(y)) for i,x,y in (s.split() for s in data)}
    assert len(c)==len(data)==72914
    measured=read(A/'saved/tall.json')
    assert len(measured)==550 and measured==[e.render(w or 0) for _,w in e.specimens()]
    ids=[e.CEDAR,e.PINE,e.MAPLE,*map(int,summary['witness']['ids'][:2]),e.BIRCH,e.ASH,3074457345618258602,2459565876494606882]
    words={str(k):[e.render(e.stored(k)),e.render(e.wire(k,e.THREE)),measured[i]] for i,k in enumerate(ids)}
    assert [k[1] for k in list(words.values())[:3]]==read(L.parent/'third-handoff/records/saved/tall.json')[3:5]+[read(L.parent/'third-handoff/records/saved/tall.json')[0]]
    former=v.matrix(e.THREE,True);new=v.matrix(parity=True);m=v.matrix()
    rank=lambda rows,q:len(v.basis(rows,q))
    cases={}; lines=[];similar=[];unsafe=[];poster=[];sums=[[0,0,0,0] for _ in range(6)]
    decoded=lru_cache(None)(e.decode)
    for n,(left,right,mask,cuts) in enumerate(e.schedules()):
        a=words[str(left)];b=words[str(right)]
        old=e.join(int(a[1],16),int(b[1],16),mask)
        x=e.join(int(a[2],16),int(b[2],16),mask)
        y=decoded(x);previous=decoded(old,e.THREE)
        lines.append(f'FRAME {n} {x:032x} {int(y is not None)} {y or 0:016x}')
        scores=sums[len(cuts)]
        scores[0]+=1
        if previous is not None and previous not in (left,right):scores[1]+=1
        if y is not None:scores[2 if y in (left,right) else 3]+=1
        if n%2:continue
        mm=mask^v.LIMIT
        if len(cuts)<=4:
            p=e.speaker_mask(cuts);a,b=c.pop(p); assert c.pop(0xffffffff^p)==(b,a)
            assert rank(m,mask)==a and rank(m,mm)==b and max(a,b)==64
        k=','.join(map(str,cuts))
        info=[rank(r,f) for r in (former,new) for f in (mask,mm)]
        cases[k]=info
        if len(cuts)==4:
            if max(info[:2])<63:unsafe.append(k)
            if y is not None:similar.append([k,0 if y==left else 1])
            if previous is not None and previous not in (left,right):poster.append(k)
    assert not c and len(lines)==72915 and len(cases)==36458 and len(unsafe)==163
    assert len(similar)==3 and len(poster)==2 and sums[4]==[62930,4,6,0] and sums[5][3]==1
    digest=hashlib.sha256('\n'.join(lines).encode()).hexdigest()
    for name in ('ports.txt','trial-rtl.txt'):
        assert digest in (A/name).read_text()
    assert sums[:5]==[[sum(p[0]),p[0][3],sum(p[1][1:3]),p[1][3]] for p in json.loads((A/'trial-rtl.txt').read_text().splitlines()[-1])[:5]]
    return dict(cases=cases,words=words,similar=similar,poster=poster,totals=sums,ex=summary['witness'],prev=list(e.THREE),taps=list(e.TAPS),layout=arm,hash=digest)
def make():
    d=validate()
    print('PASS',d['hash'],d['similar'],d['poster'],d['totals'],flush=True)
    v=json.dumps(d,separators=(',',':')).encode()
    p=A/'display.json.gz'
    if p.exists():assert gzip.decompress(p.read_bytes())==v
    else:p.write_bytes(gzip.compress(v,mtime=0))
if __name__=='__main__':make()
