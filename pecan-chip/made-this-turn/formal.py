"""Bounded comparisons with fresh inputs each clock, plus deliberately altered copies."""
from histories import *
from tempfile import TemporaryDirectory
import subprocess as sp

def prove(top,change=None):
    with TemporaryDirectory() as td:
        d=Path(td)
        design=(L/'made_this_turn.sv').read_text()
        if change:
            a,b=change
            assert design.count(a)==1
            design=design.replace(a,b)
        (d/'m.sv').write_text(design+'\n'+(L/'proof.sv').read_text())
        def call(cmd):
            p=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=60)
            if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-770:])
            return p.stdout
        pre=f'read_verilog -formal -sv m.sv; prep -flatten -top {top}; '
        call(['yosys','-Q','-T','-p',pre+'async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit trace.aig'])
        result=call(['berkeley-abc','-c','read_aiger trace.aig; frames -i -F 141; print_stats; orpos; fraig; write_aiger result.aig'])
        assert '/  141 ' in result or '/ 141 ' in result
        head,literal,*_=(d/'result.aig').read_bytes().split(b'\n',2)
        assert head.split()[3:5]==[b'0',b'1']
        if change:
            s=call(['berkeley-abc','-c','read_aiger result.aig; sat'])
            assert any(x.startswith('SATISFIABLE') for x in s.splitlines())
            print('PASS counterexample',top,change[0],flush=True)
        else:
            assert literal==b'0',(head,literal)
            print('PASS',top,'141 steps, discrepancy literal zero',flush=True)

if __name__=='__main__':
    pins()
    reopen=('DELIVER: pending<=pending &&','DELIVER: pending<=(pending || proposal) &&')
    for n in ['check','pair']:
        prove(n);prove(n,reopen)
    for fault in [('name_bit!=owner_manifest_bit','step!=127 && name_bit!=owner_manifest_bit'),
                  ('pending && live && !owner_grant && proposal && asks','pending && live && !owner_grant && proposal'),
                  ('step==SPEND && pending && live','step==SPEND && pending'),
                  ('OPEN:    pending<=live','OPEN:    pending<=1\'b1')]:
        prove('check',fault)
