"""Clocked checks with two deliberate mutations. Temporary ABC/Yosys harnesses only."""
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
L=Path(__file__).resolve().parent
def run(d,cmd):
    r=sp.run(cmd,cwd=d,timeout=155,capture_output=True,text=True)
    if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-790:])
    return r.stdout

def check(which,broken):
    boot=which=='boot'
    frames=178 if boot else 35
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        if boot:
            s=(L/'project.sv').read_text()
            swaps=[('module tt_um_pecan_wafer(', 'module tt_um_pecan_wafer(input wire [62:0] id_probe,'),
                   ('.q(bit_in)', '.q(bit_in),.factory(id_probe)')]
            if broken:swaps.append(('assign ready=step==176','assign ready=step==175'))
        else:
            s=(L/'next_mark.sv').read_text()+'\n'+(L/'receiver.sv').read_text()
            swaps=[('index>=13 && prediction','index>=13 && index!=24 && prediction')] if broken else []
        for a,b in swaps:
            assert s.count(a)==1
            s=s.replace(a,b)
        (d/'case.sv').write_text(s+'\n'+(L/'test'/(which+'_proof.sv')).read_text())
        command=f'read_verilog -formal -sv case.sv; prep -flatten -top {which}_check; async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit -symbols check.aig'
        run(d,['yosys','-T','-Q','-p',command])
        more='collapse -r -B 800000; print_stats; strash;' if boot else ''
        out=run(d,['berkeley-abc','-c',f'read_aiger check.aig; frames -i -F {frames}; print_stats; orpos; cleanup; print_stats; {more} sat'])
        answer=next(l.split()[0] for l in out.splitlines() if l.startswith(('UNSATISFIABLE','SATISFIABLE')))
        assert answer==('SATISFIABLE' if broken else 'UNSATISFIABLE'),out[-980:]
        assert 'lat =    0' in out
        if boot and not broken:assert '63/    1' in out
        print(which,frames,'mutant' if broken else 'original','disagreement',answer,flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    for target in ('reader','boot'):
        for damaged in (False,True):check(target,damaged)
