"""Pack actual word, participation, comparison and old-reader outputs in one page."""
import json,hashlib,gzip,sys
from specimens import A,L,lab,station,h,pop,cases
from count import check
from logic import check as check_log
def read(p):return json.loads(p.read_bytes())
def data():
    names,runs=cases()
    assert [station.recover(int(x,16)) for x in (L/'otp.hex').read_text().splitlines()]==names
    assert dict(ids=list(map(h,names)),runs=runs)==read(A/'cases.json')
    ck=check()
    assert ck==read(A/'counts.json')
    lines=check_log((A/'samples.txt').read_text())
    digest=hashlib.sha256(lines.encode()).hexdigest()
    assert all(('PASS '+mode+' '+digest) in (A/'build2.log').read_text() for mode in ('rtl','small','tall','mapped'))
    assert 'LAST 6 00' in lines
    outcomes=[l.split() for l in lines.splitlines() if l.startswith('CASE')]
    for r,z in zip(runs,outcomes,strict=True):
        r['word']=z[-2];r['flag']=z[-1]
    pairflags=gzip.decompress((A/'swaps.txt.gz').read_bytes()).decode().splitlines()
    d=names[3];flags=''
    for i in range(128):
        for j in range(i+1,128):
            row=pairflags[len(flags)].split()
            assert row[:3]==['FLIP',str(i),str(j)]
            assert row[3]==str((d>>i^d>>j)&1)+'0'
            flags+=row[3][0]
    assert len(flags)==len(pairflags)==8128 and flags.count('1')==4096
    for k in (2,3,4,5):
        assert lab.legal(names[k])
    mapping=read(A/'mapping.json')
    assert mapping['desk']['sources']['reader.sv']==hashlib.sha256((L/'reader.sv').read_bytes()).hexdigest()
    assert mapping['desk']['mapped']==hashlib.sha256(gzip.decompress((A/'desk.v.gz').read_bytes())).hexdigest()
    from mirror import plan,fold
    mirror=plan()
    assert mirror==read(A/'fold.json')
    assert 'SUCCESS!' in (A/'seam.txt').read_text() and 'SUCCESS!' in (A/'formal.txt').read_text()
    allruns={r['key']:r for r in runs[:44]}
    for i,(line,pick) in enumerate(zip((A/'relay.txt').read_text().splitlines(),mirror['picks'],strict=True)):
        _,n,l,r,w,f=line.split()
        assert i==int(n) and [l,r]==mirror['words'][:2] and w==mirror['heard'][i]
        decoded=fold.decode(int(w,16))
        allruns['fold'+str(i)]=dict(l=8,r=9,lm=pick,rm=f'{0xffffffff^int(pick,16):08x}',word=w,lost=[],flag=f,number=str(decoded) if decoded is not None else '')
    return dict(tags=list(map(h,names))+mirror['words'],history=allruns,
                flags=flags,capacity=ck['names'],example=ck['new_sample'],listeners=mapping['witness']['ff'])
def page():
    s=(L/'anyone.in').read_text(encoding='utf8')
    assert s.count('__DATA__')==1
    return s.replace('__DATA__',json.dumps(data(),separators=(',',':'))).encode()
def main():
    if not __debug__:raise RuntimeError("enable Python assertions")
    p=L/'Anyone-Else.html';v=page()
    if '--write' in sys.argv:
        if p.exists():assert b'<title>Anyone Else?' in p.read_bytes()
        p.write_bytes(v)
    assert p.read_bytes()==v
    print('PASS boot names, 80 frame results, mapped observer, 8,128 coupled changes and viewer')
if __name__=='__main__':main()
