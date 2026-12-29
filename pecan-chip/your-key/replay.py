"""Offline synthetic controls. This program cannot enroll or contact a key."""
from pathlib import Path
import json,sys,subprocess as sp,tempfile

L=Path(__file__).resolve().parent
BASE=L/'rtl' if (L/'rtl').is_dir() else None

def check():
    if not __debug__:raise RuntimeError('Enable assertions')
    cases=json.loads((L/'cases.json').read_text())
    assert [v[0] for v in cases]==['Pair','Approve','Ask again','Old reply','Changed scope','No report']
    assert [v[1] for v in cases]==['00','10','00','00','00','00']
    expected=json.dumps(cases,ensure_ascii=False,separators=(',',':'))
    assert 'const trials='+expected+';' in (L/'Your-Key.html').read_text(encoding='utf8')
    print('PASS six recorded cases, one review and zero spend')
    return cases

def circuit(cases):
    src=BASE or L.parent/'at-retirement'
    cpu=BASE or L.parents[1]/'ember-core'
    lamp=BASE or L.parent/'still-no'
    files=[cpu/'math_unit.sv',*(src/name for name in ('offer.sv','ember_offer_core.sv','retirement_gate.sv','ember_pecan.sv')),lamp/'lamp.sv']
    with tempfile.TemporaryDirectory() as tmp:
        sp.run(['iverilog','-g2012','-s','lamp','-o','test',*files],cwd=tmp,check=True,timeout=90)
        controls=[];expected=[]
        for i,(kind,bits,*_) in enumerate(cases,1):
            # Supply the recorded host decision; owner grant never rises.
            review=int(kind=='Approve')
            controls+=['1',str(review),'0 1 0']
            expected.extend([f'CAPTURE {i} 1 1',f'REVIEW {i} {review}',f'RESULT {i} {bits}'])
        r=sp.run(['vvp','-i','test'],cwd=tmp,text=True,input='\n'.join(controls+['0','']),capture_output=True,check=True,timeout=90)
        lines=[s for s in r.stdout.splitlines() if s.startswith(('CAPTURE ','REVIEW ','RESULT '))]
        assert lines==expected
        print('PASS six simulated retirements with recorded controls, one review and no spend')

if __name__=='__main__':
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all for the circuit')
    cases=check()
    if '--all' in sys.argv:circuit(cases)
