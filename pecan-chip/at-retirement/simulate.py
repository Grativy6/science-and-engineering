"""Compare event edges, architecture and stored results with explicit expectations."""
from assemble import *
from programs import *
import subprocess as sp,tempfile,json

FIELDS='running open capture issue retire fault store review spend report'.split()
def invoke(d,args):
    r=sp.run(args,cwd=d,timeout=460,text=True,capture_output=True)
    if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-900:])
    return r.stdout
def packet(i,t):
    out=[f'{i} {t.cycles} {len(t.rom)} {len(t.data)} {t.owner:032x}']
    for seq in (t.rom,t.data):out.append(' '.join(f'{w:x}' for w in seq))
    for k in range(t.cycles):
        controls,alt=t.control(k);out.append(f'{controls:x} {alt:x}')
    return '\n'.join(out)+'\n'
def read(lines,t):
    trace=[]
    for k,l in enumerate(lines):
        _,n,pc,inst,signals,ad,datum,after,post,acc=l.split()
        assert int(n)==k and len(signals)==10 and len(post)==3
        r=dict(k=k,pc=int(pc,16),inst=inst.upper(),after=int(after,16),acc=acc.upper(),
               **dict(zip(FIELDS,map(int,signals),strict=True)),**dict(zip(['request','halt','trap'],map(int,post),strict=True)))
        r['controls']=t.control(k)[0]
        if r['store']:r['write']=[int(ad,16),int(datum,16)]
        assert r['request']==r['retire']
        if r['issue']:assert r['pc']==r['after'] and not r['store']
        if r['retire']:
            assert k%6==1 and k>0 and trace[-1]['issue'] and r['pc']==trace[-1]['pc']
            assert r['after']==(r['pc']+1)%256 and not r['store'] and not r['trap']
        if r['fault']:assert not r['store'] and r['after']==r['pc'] and r['trap'] and r['halt']
        if k not in t.reset and r['running']:
            assert r['open']==(k%6==0) and r['capture']==(k%6==1)
            assert r['report']==int(bool(r['review'] or (k%6==5 and trace[-1]['spend'])))
        trace.append(r)
    assert len(trace)==t.cycles
    observed=tuple([v['k'] for v in trace if v[f]] for f in ['issue','retire','review','spend','fault'])
    assert observed==t.events,(t.title,observed,t.events)
    assert tuple((v['k'],*v['write']) for v in trace if v['store'])==t.stores,t.title
    assert int(trace[-1]['acc'],16)==t.acc,t.title
    if t.title=='Bad tag':assert not any(r['running'] for r in trace)
    return dict(title=t.title,note=t.description,trace=trace)
def run(group,net=None):
    generate()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'programs.txt').write_text(''.join(packet(n,t) for n,t in enumerate(group)))
        invoke(d,['iverilog','-g2012','-s','run','-o','sim',*(net or sources()),L/'test/run.sv'])
        result=invoke(d,['vvp','sim']).splitlines()
        cases=[]
        for line in result:
            if line.startswith('BOOT '):
                assert int(line.split()[1])==len(cases) and int(line.split()[2],16)==TAG
                cases.append([])
            if line.startswith('T '):cases[-1].append(line)
        parsed=[read(rows,t) for rows,t in zip(cases,group,strict=True)]
        digest=hashlib.sha256(json.dumps(parsed,sort_keys=True).encode()).hexdigest()
        print('PASS',len(parsed),'programs',sum(t.cycles for t in group),'execution edges',digest,flush=True)
        return parsed
def suite(record=False,net=None):
    rows=cases()+list(arithmetic([(0xbf800000,0x3f800000),(0x3f800400,0x3f7ff800)],(0,0xb2800000),0))
    traces=run(rows,net)
    p=L/'traces.json'
    if record:
        with p.open('x') as h:h.write(json.dumps(traces,separators=(',',':'))+'\n')
    assert traces==json.loads(p.read_text())
def isa():
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        invoke(d,['iverilog','-g2012','-s','isa','-o','isa',*sources(),CPU/'ember_core.sv',L/'test/isa.sv'])
        out=invoke(d,['vvp','isa'])
        assert 'PASS 65536' in out
        print(out.splitlines()[0],flush=True)
if __name__=='__main__':
    suite(sys.argv[1:]==['--record']);isa()
