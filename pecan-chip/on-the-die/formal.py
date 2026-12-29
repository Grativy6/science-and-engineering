"""Abstract the signature engine to test its downstream authority boundary."""
from pathlib import Path
import subprocess as sp,tempfile
L=Path(__file__).resolve().parent
def check(change=None):
    original=L/'baseline' if (L/'baseline').is_dir() else L.parent/'at-retirement'
    s=(L/'local_review.sv').read_text()
    s=s.replace('module local_review(','module local_review(input wire [7:0] k,input wire successful,')
    s=s.replace('review_cpu verify(.*);',"""assign issued_at=1000;assign sign_count=4;
    assign done=k>=4;assign running=k==2||k==3;
    assign trap=0;assign ticks=0;assign low_sp=0;
    assign result=successful?32'ha501:32'd6;""")
    if change:
        a,b=change
        assert s.count(a)==1
        s=s.replace(a,b)
    # These instructions are MOVI, BNE and OFFER only. The math datapath
    # cannot affect their outcomes.
    s+='''\nmodule ember_math(input wire [1:0] op,input wire [31:0] a,b,c,
    output wire [31:0] result,output wire fault);
    assign result=0;assign fault=0;
    endmodule\n'''
    s+='\n'.join((original/n).read_text() for n in ('offer.sv','ember_offer_core.sv','retirement_gate.sv','ember_pecan.sv'))
    s+='\n'+(L/'test/guard.sv').read_text()
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);(d/'test.sv').write_text(s)
        def cmd(args):
            p=sp.run(args,cwd=d,text=True,capture_output=True,timeout=75)
            if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-700:])
            return p.stdout
        cmd(['yosys','-Q','-T','-p','read_verilog -formal -sv test.sv; prep -flatten -top check; async2sync; memory_map; opt; techmap; opt -full; dffunmap; aigmap; opt_clean; write_aiger -zinit test.aig'])
        log=cmd(['berkeley-abc','-c','read_aiger test.aig; frames -i -F 145; print_stats; orpos; fraig; write_aiger out.aig'])
        assert '/  145 ' in log or '/ 145 ' in log
        h,v,*_=(d/'out.aig').read_bytes().split(b'\n',2)
        assert h.split()[3:5]==[b'0',b'1']
        if v==b'0':ok=True
        else:
            s=cmd(['berkeley-abc','-c','read_aiger out.aig; sat'])
            ok=next(l.split()[0] for l in s.splitlines() if l.startswith(('UNSATISFIABLE','SATISFIABLE')))=='UNSATISFIABLE'
        assert ok==(change is None)
        print('PASS',change[0] if change else '145-step control comparison','no discrepancy' if ok else 'failure detected',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable Python assertions')
    check()
    for change in [('!record_only &&',''),('!already_used &&',''),('current && confirmed','current'),
                   ('review=route && can_review','review=route'),('signature_ok && armed','done && armed')]:
        check(change)
