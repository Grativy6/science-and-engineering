"""Three symbolic comparisons with intentional failing controls, no project file writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp,shutil,sys
from verify import matrix

L=Path(__file__).resolve().parent
def run(d,cmd):
    p=sp.run(cmd,cwd=d,timeout=90,capture_output=True,text=True)
    if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-700:])
    return p.stdout
def test():
    if not __debug__:raise RuntimeError('Use Python with assertions on')
    m=matrix()
    spec=''.join(f"assign expected[{i}] = ~^(window & 64'h{v:016x});\n" for i,v in enumerate(m[56:64]))
    assert spec==(L/'test/rows.vh').read_text()
    for broken in [False,True]:
        with TemporaryDirectory() as td:
            d=Path(td);(d/'test').mkdir()
            for f in ('fold_byte.sv','receiver.sv','test/rows.vh','test/receiver.sv','test/receiver.ys','test/byte.sv','test/byte.ys'):
                shutil.copyfile(L/f,d/f)
            script=d/'test/byte.ys'
            if broken:
                p=d/'fold_byte.sv';s=p.read_text();assert s.count('^ w[3:0] ^')==1
                p.write_text(s.replace('^ w[3:0] ^','^'))
                script.write_text(script.read_text().replace('-verify ',''))
            s=run(d,['yosys','-T','-Q','-s','test/byte.ys'])
            assert ('model found: FAIL!' if broken else 'no model found: SUCCESS!') in s
            print('byte',next(l for l in s.splitlines() if 'SAT proof' in l))
            if broken:
                shutil.copyfile(L/'fold_byte.sv',d/'fold_byte.sv')
                p=d/'receiver.sv'
                p.write_text(p.read_text().replace('if(digit!=expected[7:4])','if(index!=31 && digit!=expected[7:4])'))
            run(d,['yosys','-T','-Q','-s','test/receiver.ys'])
            s=run(d,['berkeley-abc','-c','read_aiger check.aig; frames -i -F 34; print_stats; orpos; print_stats; sat'])
            assert '/   34 ' in s and 'lat =    0' in s
            answer=next(l.split()[0] for l in s.splitlines() if l.startswith(('UNSATISFIABLE','SATISFIABLE')))
            assert answer==('SATISFIABLE' if broken else 'UNSATISFIABLE')
            print('receiver',('ignore last digit' if broken else 'all 32 digits'),'disagreement in 34 frames:',answer)
def boot():
    # The behavioral memory interface is replaced by a stable symbolic row.
    # No ordinary pin gains this probe in the design.
    for damaged in (False,True):
        with TemporaryDirectory() as td:
            d=Path(td);(d/'test').mkdir()
            for f in ('test/boot_proof.sv','test/boot.ys'):shutil.copyfile(L/f,d/f)
            s=(L/'project.sv').read_text()
            for a,b in [('module tt_um_pecan_wafer(', 'module tt_um_pecan_wafer(input wire [62:0] id_probe,'),
                        ('.q(bit_in)', '.q(bit_in),.factory(id_probe)')]:
                assert s.count(a)==1;s=s.replace(a,b)
            if damaged:
                assert s.count('assign ready=step==176')==1
                s=s.replace('assign ready=step==176','assign ready=step==175')
            (d/'instrumented.sv').write_text(s)
            run(d,['yosys','-T','-Q','-s','test/boot.ys'])
            out=run(d,['berkeley-abc','-c','read_aiger boot.aig; frames -i -F 178; orpos; cleanup; print_stats; collapse -r -B 800000; print_stats; strash; sat'])
            answer=next(l.split()[0] for l in out.splitlines() if l.startswith(('UNSATISFIABLE','SATISFIABLE')))
            # The early side effect is unconditional, so ABC can remove all inputs.
            if not damaged:assert '63/    1' in out
            assert answer==('SATISFIABLE' if damaged else 'UNSATISFIABLE')
            print('boot',('early release' if damaged else 'correct release'),'disagreement in 178 frames:',answer)
if __name__=='__main__':
    test();boot()
