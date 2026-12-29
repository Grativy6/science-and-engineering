"""Symbolic comparisons over all digital samples, then over all veto histories."""
from deps import *
from tempfile import TemporaryDirectory
import subprocess as sp

def call(d,cmd):
    r=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=100)
    if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-970:])
    return r.stdout
def prove(name,variant=''):
    with TemporaryDirectory() as td:
        d=Path(td)
        s='\n'.join(p.read_text() for p in [*inputs(),L/'test/proof.sv'])
        if variant=='unbound':
            old='(q[4]==selected_b)'
            assert s.count(old)==1
            s=s.replace(old,"(1'b1)")
        elif variant=='one_more':
            s=s.replace('same?14:6','same?14:7')
        elif variant=='equal_bit':
            s=s.replace('same?14:6','same?15:6')
        elif variant:
            old="byte_in=veto ?"
            assert s.count(old)==1
            s=s.replace(old,f"byte_in=veto && k!={int(variant)} ?")
        (d/'check.sv').write_text(s)
        pre=f'read_verilog -sv -formal check.sv; prep -flatten -top {name}; '
        if name!='stream':
            out=call(d,['yosys','-Q','-T','-p',pre+'sat -prove bad 0'])
            assert ('model found: FAIL' if variant else 'no model found: SUCCESS') in out,out[-400:]
        else:
            call(d,['yosys','-Q','-T','-p',pre+'async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit -symbols read.aig'])
            out=call(d,['berkeley-abc','-c','read_aiger read.aig; frames -i -F 36; print_stats; orpos; cleanup; print_stats; sat'])
            assert '/   36 ' in out and 'lat =    0' in out
            verdict=next(s.split()[0] for s in out.splitlines() if s.startswith(('UNSATISFIABLE','SATISFIABLE')))
            assert verdict==('SATISFIABLE' if variant else 'UNSATISFIABLE')
        print('PASS',name,variant or 'original','counterexample' if variant else 'no disagreement',flush=True)
if __name__=='__main__':
    pins()
    for name,variants in [('thresholds',['','unbound']),('crossed',['','one_more','equal_bit']),('stream',['','1','25','33'])]:
        for v in variants:prove(name,v)
