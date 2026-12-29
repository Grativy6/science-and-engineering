"""Check the switch-to-sampler contract using temporary Yosys and ABC designs."""
from deps import *
from tempfile import TemporaryDirectory
import subprocess as sp

def call(d,cmd):
    r=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=90)
    if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-850:])
    return r.stdout

def prove(name,skip=0):
    with TemporaryDirectory() as td:
        d=Path(td)
        s=(L/'test/proof.sv').read_text()
        if skip:
            # Deliberately lose the high conductor's port evidence at one edge.
            a='wire [24:0] received=q;'
            assert s.count(a)==1
            s=s.replace(a,f'wire [24:0] received=k=={skip} ? {{b[0],q[23:0]}} : q;')
        design=sources()+[L/'pilots.sv',L/'test/pilot_proof.sv']
        (d/'check.sv').write_text('\n'.join([p.read_text() for p in design]+[s]))
        prefix=f'read_verilog -formal -sv check.sv; prep -flatten -top {name}; '
        if name.endswith('_proof'):
            result=call(d,['yosys','-T','-Q','-p',prefix+'sat -verify -prove bad 0'])
            assert 'no model found: SUCCESS' in result
            print('PASS',name,'all binary inputs',flush=True)
            return
        call(d,['yosys','-T','-Q','-p',prefix+'async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit -symbols stream.aig'])
        pre='read_aiger stream.aig; frames -i -F 36; print_stats; orpos; '
        if name.endswith('clean'):
            report=call(d,['berkeley-abc','-c',pre+'fraig; write_aiger check.aig'])
            assert '/   36 ' in report
            header,literal,*_=(d/'check.aig').read_bytes().split(b'\n',2)
            assert header.split()[0]==b'aig' and header.split()[3:]==[b'0',b'1',b'0'] and literal==b'0',header
            print('PASS',name,'matches original, 36 steps, discrepancy literal 0',flush=True)
            return
        out=call(d,['berkeley-abc','-c',pre+'cleanup; print_stats; sat'])
        assert 'lat =    0' in out and '/   36 ' in out
        answer=next(l.split()[0] for l in out.splitlines() if l.startswith(('UNSATISFIABLE','SATISFIABLE')))
        assert answer==('SATISFIABLE' if skip else 'UNSATISFIABLE'),out[-760:]
        print('PASS',name,'omit slot',skip or 'none','36 steps, discrepancy',answer,flush=True)
if __name__=='__main__':
    pins()
    for top in ['level_proof','splice_proof','clean','trace']:prove(top)
    for slot in (1,25,33):prove('trace',slot)
    prove('probes')
    prove('pilot_clean')
