"""Check independent projection certificates and bind examples to actual routed digital readbacks."""
from pathlib import Path
import sys,gzip,json,hashlib
L=Path(__file__).resolve().parent
A=L/'records'
sys.path.insert(0,str(L))
import verify as v,examples as e
from test_link import render
def read(p):return json.loads(p.read_bytes())
def records():
    ranks=read(L/'ranks.json')
    c={int(k):(4*int(x),4*int(y)) for k,x,y in (l.split() for l in gzip.decompress((A/'rank-list.txt.gz').read_bytes()).decode().splitlines())}
    assert len(c)==9984
    words=read(A/'saved/tall.json')
    assert words==[render(b or 0) for a,b in e.specimens()]
    assert words[:3]==[render(e.wire(s)) for s in (e.MAPLE,e.ASH,e.BIRCH)]
    assert [render(e.stored(s)).lower() for s in (e.MAPLE,e.ASH,e.BIRCH)]==read(L.parent/'anyone-else/records/fold.json')['words']
    m=v.matrix();real=v.matrix(parity=True);old=v.matrix(True,True)
    sites={};checks=[];num=0;triples=[]
    def rnk(rows,q):return [len(v.basis(rows,x)) for x in (q,v.LIMIT^q)]
    for i,(x,y,q,cut) in enumerate(e.schedules()):
        raw=e.join(e.stored(x),e.stored(y),q);w=e.join(e.wire(x),e.wire(y),q)
        val=e.decode(w)
        checks.append(f'FRAME {i} {w:032x} {int(val is not None)} {val or 0:016x}')
        if i%2:continue
        if i<9984:
            left=e.nibble_pattern(q);right=0xffffffff^left
            a=rnk(m,q)
            assert a==list(c[left])==list(reversed(c[right])) and max(a)==64
        k=','.join(map(str,cut));p=rnk(real,q);b=rnk(old,q)
        if i<9984:
            assert max(p)==63
            if max(b)<63:num+=1
            if len(cut)==3 and e.decode(raw,True) not in (x,y,None):triples.append(k)
        sites[k]=b+p
    digest=hashlib.sha256('\n'.join(checks).encode()).hexdigest()
    assert len(triples)==225 and num==2255 and len(sites)==4993
    for f in ['ports.txt','trial-rtl.txt']:assert digest in (A/f).read_text()
    names={str(i):[render(e.stored(i)),render(e.wire(i))] for i in [e.MAPLE,e.ASH,e.BIRCH,*map(int,ranks['witness']['ids'][:2])]}
    for f,h in read(A/'tall/hashes.json').items():
        p=A/'tall'/f if (A/'tall'/f).exists() else L/'tall'/f
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    assert hashlib.sha256((L/'project.sv').read_bytes()).hexdigest()==(A/'project.sha256').read_text().strip()
    for z in [1844674407370955161,614891469123651720]:
        names[str(z)]=[e.render(e.stored(z)),e.render(e.wire(z))]
    return dict(sites=sites,names=names,good=triples,wireTaps=ranks['taps'],metrics=read(A/'tall/metrics.json'),
                old=ranks['old63'],new=ranks['wire64'],witness=ranks['witness'])
def page():
    s=(L/'handoff.in').read_text(encoding='utf8')
    assert s.count('__DATA__')==1
    return s.replace('__DATA__',json.dumps(records(),separators=(',',':'))).encode()
if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    p=L/'Third-Handoff.html';s=page()
    if sys.argv[1:]==['--write']:
        if p.exists():assert b'<title>The Third Handoff' in p.read_bytes()
        p.write_bytes(s)
    assert p.read_bytes()==s
    print('PASS every ordered 64-bit projection, every Maple/Ash result, routed reads, original names, viewer',len(s))
