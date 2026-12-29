"""The unchanged slot gate under arbitrary two-turn control sequences."""
from pathlib import Path
import tempfile,subprocess as sp,hashlib
L=Path(__file__).resolve().parent
def check():
    if not __debug__:raise RuntimeError('Enable assertions')
    f=(L/'rtl' if (L/'rtl').is_dir() else L.parent/'at-retirement')/'retirement_gate.sv'
    if not f.exists():raise FileNotFoundError('Place this directory next to at-retirement')
    for mode in ('original','ignored delivery','ignored spend'):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)
            s=f.read_text()
            if mode=='ignored delivery':
                s=s.replace('request_q && live && !owner_grant','request_q && !owner_grant')
            if mode=='ignored spend':
                s=s.replace('pending && live && owner_grant;','pending && owner_grant;',1)
            (d/'formal.sv').write_text(s+'\n'+(L/'test/deny.sv').read_text())
            def run(cmd):
                r=sp.run(cmd,cwd=d,capture_output=True,text=True,timeout=80)
                if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-650:])
                return r.stdout
            run(['yosys','-Q','-T','-p','read_verilog -formal -sv formal.sv; prep -flatten -top check; async2sync; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit m.aig'])
            info=run(['berkeley-abc','-c','read_aiger m.aig; frames -i -F 141; print_stats; orpos; fraig; write_aiger result.aig'])
            assert '/  141 ' in info or '/ 141 ' in info
            header,value,*_=(d/'result.aig').read_bytes().split(b'\n',2)
            assert header.split()[3:5]==[b'0',b'1']
            if value==b'0':ok=True
            else:
                log=run(['berkeley-abc','-c','read_aiger result.aig; sat'])
                verdict=next(z.split()[0] for z in log.splitlines() if z.startswith(('SATISFIABLE','UNSATISFIABLE')))
                ok=verdict=='UNSATISFIABLE'
            assert ok==(mode=='original'),mode
            print('PASS',mode,'141 samples,','no discrepancy' if ok else 'counterexample')
if __name__=='__main__':check()
