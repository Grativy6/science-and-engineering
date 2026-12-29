"""Use the independently verified compact schedule table."""
from material import A,L,read,e,hashlib,json,gzip,sys
def page():
    data=json.loads(gzip.decompress((A/'display.json.gz').read_bytes()))
    assert len(data['cases'])==36458 and data['hash'] in (A/'ports.txt').read_text()
    assert data['taps']==list(e.TAPS) and data['prev']==list(e.THREE)
    assert data['cases']['1,2,3,18']==[60,60,63,63]
    assert data['cases']['3,7,13,20,26'][2:]==[60,60]
    assert data['similar'][0]==['12,13,21,22',0]
    body=(L/'handoff.in').read_text(encoding='utf8');assert body.count('__DATA__')==1
    return body.replace('__DATA__',json.dumps(data,separators=(',',':'))).encode()
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    s=page();p=L/'Fourth-Handoff.html'
    if sys.argv[1:]==['--write']:
        if p.exists():assert b'<title>The Fourth Handoff' in p.read_bytes()
        p.write_bytes(s)
    assert p.read_bytes()==s
    print('PASS checked table and page',len(s))
