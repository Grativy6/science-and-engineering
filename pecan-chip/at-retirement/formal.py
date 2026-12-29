"""Verify the actual combined control with arbitrary datapath fault signals."""
from assemble import *
from tempfile import TemporaryDirectory
import subprocess as sp
def formal(change=None):
    generate()
    with TemporaryDirectory() as td:
        d=Path(td)
        s='\n'.join(p.read_text() for p in sources()[1:])
        for name in ['ember_pecan #(', 'ember_offer_core(',]:
            start=s.index('module '+name)
            slot=s.index('input wire',start)
            s=s[:slot]+'input wire math_bad,addr_bad, '+s[slot:]
        s=edit(s,'wire out_of_bounds=|effective[31:9];','wire out_of_bounds=addr_bad;')
        s=edit(s,'ember_math alu(op==6?2\'d0:op==7?2\'d1:2\'d2,va,vb,vd,math_data,math_fault);',
               'assign math_data=0;assign math_fault=math_bad;')
        if change:s=edit(s,*change)
        (d/'pair.sv').write_text(s+'\n'+(L/'test/spec.sv').read_text())
        def cmd(args):
            p=sp.run(args,cwd=d,text=True,capture_output=True,timeout=90)
            if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-790:])
            return p.stdout
        cmd(['yosys','-Q','-T','-p','read_verilog -formal -sv pair.sv; prep -flatten -top check; async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit m.aig'])
        log=cmd(['berkeley-abc','-c','read_aiger m.aig; frames -i -F 141; print_stats; orpos; fraig; write_aiger result.aig'])
        assert '/  141 ' in log or '/ 141 ' in log
        h,z,*_=(d/'result.aig').read_bytes().split(b'\n',2)
        assert h.split()[3:5]==[b'0',b'1']
        if change:
            out=cmd(['berkeley-abc','-c','read_aiger result.aig; sat'])
            assert any(l.startswith('SATISFIABLE') for l in out.splitlines()),out[-300:]
            print('PASS counterexample for altered copy',change[0],flush=True)
        else:
            if z!=b'0':
                out=cmd(['berkeley-abc','-c','read_aiger result.aig; sat'])
                assert any(l.startswith('UNSATISFIABLE') for l in out.splitlines()),out[-310:]
            print('PASS 141-step control comparison, no discrepancy',flush=True)
if __name__=='__main__':
    formal()
    for error in [('instruction==16\'h9000','instruction[15:12]==9'),
                  ('held && at_capture && !stall','held && at_capture'),
                  ('request_q<=at_capture && retire_offer','request_q<=at_capture'),
                  ('|| trap || fault_probe','|| trap'),
                  ('name_bit!=owner_manifest_bit','step!=127 && name_bit!=owner_manifest_bit')]:
        formal(error)
