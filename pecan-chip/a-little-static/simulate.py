"""Run all three physical mappings on the same sequence of delivery cases."""
from trials import *
import subprocess as sp, tempfile, json

def execute(d,cmd):
    p=sp.run(cmd,cwd=d,timeout=450,capture_output=True,text=True)
    if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-800:])
    return p.stdout

def run(src,record=False):
    pins()
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        want,info=emit(d)
        execute(d,['iverilog','-g2012','-s','wave','-o','probe',*src,L/'test/wave.sv'])
        actual=[s for s in execute(d,['vvp','probe']).splitlines() if s.startswith('R ')]
        for a,b in zip(want,actual,strict=True):
            if a!=b:raise AssertionError((a,b))
        digest=hashlib.sha256('\n'.join(actual).encode()).hexdigest()
        info.update(count=len(actual),trace=digest)
        if record:
            with (L/'traces.json').open('x') as h:h.write(json.dumps(info,indent=2)+'\n')
        assert json.loads((L/'traces.json').read_text())==info
        print('PASS',len(actual),'three-way frames',digest,flush=True)
        for k,z in info['groups'].items():print(k,*z)
        for p in range(3):
            m=info['intervals'][p]
            print(PROFILES[p],'B0 to A1',m[2][1],'B0 to A0',m[2][0],'B1 to A0',m[3][0])

if __name__=='__main__':run(inputs(),sys.argv[1:]==['--record'])
