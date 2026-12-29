"""Check combinational logic and the finite complete reader protocol."""
from deps import *
import subprocess as sp
from tempfile import TemporaryDirectory

def call(d,cmd):
    r=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=115)
    if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-850:])
    return r.stdout

def prove(name,skip=0):
    with TemporaryDirectory() as td:
        d=Path(td)
        s=(LAB/'test/proof.sv').read_text()
        if skip:
            # Deliberately authorize the lowest switch for this one slot,
            # even when other lanes disagree. Never change the saved device.
            s=s.replace('aa=a;',f"aa=k=={skip} ? {{5{{!b[0]}}}} : a;")
            s=s.replace('bb=b;',f"bb=k=={skip} ? {{5{{b[0]}}}} : b;")
        (d/'check.sv').write_text('\n'.join([p.read_text() for p in sources()]+[s]))
        prefix=f'read_verilog -formal -sv check.sv; prep -flatten -top {name}; '
        if name=='one_sample':
            result=call(d,['yosys','-T','-Q','-p',prefix+'sat -verify -prove bad 0'])
            assert 'no model found: SUCCESS' in result
            print('PASS combinational check, all 26 input bits',flush=True)
            return
        call(d,['yosys','-T','-Q','-p',prefix+'async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit -symbols stream.aig'])
        if name=='transparent':
            # On this pinned flow the two muxes reduce to identical logic.
            # Check the one remaining output literal before cleanup drops it.
            report=call(d,['berkeley-abc','-c','read_aiger stream.aig; frames -i -F 36; print_stats; orpos; write_aiger check.aig'])
            assert '/   36 ' in report
            header,literal,*_=(d/'check.aig').read_bytes().split(b'\n',2)
            assert header.split()[0]==b'aig' and header.split()[3:]==[b'0',b'1',b'0'] and literal==b'0'
            print('PASS legal handoffs, OR of all 36 discrepancies is literal zero',flush=True)
            return
        out=call(d,['berkeley-abc','-c','read_aiger stream.aig; frames -i -F 36; print_stats; orpos; cleanup; print_stats; sat'])
        assert 'lat =    0' in out and '/   36 ' in out
        answer=next(l.split()[0] for l in out.splitlines() if l.startswith(('UNSATISFIABLE','SATISFIABLE')))
        assert answer==('SATISFIABLE' if skip else 'UNSATISFIABLE'),out[-760:]
        print('PASS',name,'omit slot',skip or 'none','36 frames, discrepancy',answer,flush=True)
if __name__=='__main__':
    pins()
    prove('one_sample')
    prove('frame')
    prove('upset')
    prove('transparent')
    for slot in (1,25,33):prove('frame',slot)
