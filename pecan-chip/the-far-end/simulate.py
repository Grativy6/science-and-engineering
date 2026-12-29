"""Drive exactly the same four receivers at source or mapped cell level."""
from trials import *
from tempfile import TemporaryDirectory
import subprocess as sp,hashlib

def call(d,cmd):
    p=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=420)
    if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-760:])
    return p.stdout
def check(data,src):
    pins()
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        want,info=emit(d)
        if data:assert json.loads((L/'results.json').read_text())==info
        call(d,['iverilog','-g2012','-s','wires','-o','test',*src,L/'test/wires.sv'])
        lines=call(d,['vvp','test']).splitlines()
        found=[v for v in lines if v.startswith('F ')]
        assert len(found)==len(want)
        for v,w in zip(found,want,strict=True):
            if v!=w:raise AssertionError((v,w))
        print('PASS',len(want),'four-way frames',hashlib.sha256('\n'.join(found).encode()).hexdigest(),flush=True)
        for tag in ('Birch','invisible','persistent','same at ready','one equal slot','kept through probes','identical through probes','wire exchange','identical observation'):
            print(tag,*info['groups'][tag])
        print('pair counts by distance',*info['distances'])
        return info
if __name__=='__main__':
    fresh=sys.argv[1:]==['--record']
    info=check(not fresh,sources()+[L/'pilots.sv'])
    if fresh:
        with (L/'results.json').open('x') as f:f.write(json.dumps(info,indent=2)+'\n')
