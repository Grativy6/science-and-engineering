"""Compare every clocked result with the reference model in an isolated directory."""
from trials import *
import subprocess as sp,tempfile

def invoke(d,cmd):
    c=sp.run(cmd,cwd=d,text=True,capture_output=True,timeout=520)
    if c.returncode:
        raise RuntimeError((c.stdout+c.stderr)[-950:])
    return c.stdout.splitlines()
def test(route_files,frame_files,checks=True):
    pins()
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        expected,c=emit(d)
        if checks:
            assert c==json.loads((LAB/'counts.json').read_text())
        for top,src in [('route',route_files),('frames',frame_files)]:
            invoke(d,['iverilog','-g2012','-s',top,'-o','probe',*src,LAB/'test'/(top+'.sv')])
            lines=invoke(d,['vvp','probe'])
            for line in lines:
                if line.startswith('PASS '):print(line,flush=True)
            if top=='route':
                assert 'PASS route 1048576 complete values, 2048 whole, 1046528 blocked' in lines
            else:
                data=[l for l in lines if l.startswith('F ')]
                assert expected==data and len(data)==36970
                print('PASS all verdicts and serials',hashlib.sha256('\n'.join(data).encode()).hexdigest(),flush=True)
        return c

if __name__=='__main__':
    make=sys.argv[1:]==['--record']
    c=test(sources(),sources(),not make)
    if make:
        with (LAB/'counts.json').open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
