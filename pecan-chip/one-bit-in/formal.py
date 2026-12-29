"""Finite reference comparison on the toy model. All control inputs vary."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
L=Path(__file__).resolve().parent
def prove(pair):
    with TemporaryDirectory() as d:
        s=(L/'one_bit_in.sv').read_text()
        if pair:
            a,b=pair
            assert s.count(a)==1
            s=s.replace(a,b)
        (Path(d)/'m.sv').write_text(s+'\n'+(L/'proof.sv').read_text())
        def call(cmd):
            r=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=80)
            if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-570:])
            return r.stdout
        call(['yosys','-T','-Q','-p','read_verilog -sv -formal m.sv; prep -flatten -top check; async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit check.aig'])
        out=call(['berkeley-abc','-c','read_aiger check.aig; frames -i -F 137; print_stats; orpos; fraig; write_aiger out.aig'])
        assert '/  137 ' in out or '/ 137 ' in out,out[-460:]
        head,literal,*_=(Path(d)/'out.aig').read_bytes().split(b'\n',2)
        assert head.split()[3:5]==[b'0',b'1']
        if pair:
            result=call(['berkeley-abc','-c','read_aiger out.aig; sat'])
            assert any(x.startswith('SATISFIABLE') for x in result.splitlines()),result[-310:]
            print('PASS altered copy detected',pair[0])
        else:
            assert literal==b'0',(head,literal)
            print('PASS all 128 manifest bits and two complete slots, zero differences')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    for change in (None,('name_bit!=owner_manifest_bit','step!=127 && name_bit!=owner_manifest_bit'),
                   ('proposal && asks','proposal'),('step==130 && pending && live','step==130 && pending')):
        prove(change)
