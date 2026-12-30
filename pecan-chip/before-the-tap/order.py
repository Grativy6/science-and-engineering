"""Independent bounded safety check on the panel control, with negative controls."""
from pathlib import Path
import tempfile,subprocess as sp
L=Path(__file__).resolve().parent
def prove(edit=None):
    if not __debug__:raise RuntimeError('Use assertions')
    s=(L/'consent.sv').read_text()
    if edit:
        a,b=edit
        assert s.count(a)==1
        s=s.replace(a,b)
    with tempfile.TemporaryDirectory() as d:
        (Path(d)/'gate.sv').write_text(s+'\n'+(L/'test/order.sv').read_text())
        cmds='read_verilog -formal -sv gate.sv; prep -flatten -top check; opt; sat -seq 20 -set-at 1 reset_n 0 -prove bad 0'
        r=sp.run(['yosys','-Q','-T','-p',cmds],cwd=d,timeout=80,text=True,capture_output=True)
        if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-490:])
        assert ('model found: FAIL' if edit else 'no model found: SUCCESS') in r.stdout,r.stdout[-490:]
        print('PASS',edit[0] if edit else '20 control samples','counterexample' if edit else 'release ordering',flush=True)
if __name__=='__main__':
    prove()
    for pair in [('if(seen==3 && !button)','if(seen==3)'),('if(last_pixel)state','if(1)state'),
                 ('|| missing ||','||'),('seen==3 &&','seen>=2 &&'),('if(button)state','if(1)state'),
                 ('cancel || unhealthy ||','cancel ||')]:
        prove(pair)
