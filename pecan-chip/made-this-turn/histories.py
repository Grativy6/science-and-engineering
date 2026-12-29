"""Paired traces. The history labels are for people. The circuit sees only pins."""
from pathlib import Path
from dataclasses import dataclass,asdict
import json,sys,hashlib
L=Path(__file__).resolve().parent
OLD=L/'baseline' if (L/'baseline').is_dir() else L.parent/'one-bit-in'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pins():
    if not __debug__:raise RuntimeError('Use Python assertions')
    assert sha(OLD/'one_bit_in.sv')==(L/'prior.sha256').read_text().split()[0]
@dataclass(frozen=True)
class Trace:
    title:str
    wave:int=6
    valid:int=63
    stop:int=0
    grant:int=24
    cue:int=1
    note:str=''

def result(t,new):
    ok=lambda j:bool((t.valid & ~t.stop)>>j&1)
    held=lambda j:bool(t.grant>>j&1)
    observed=bool(t.wave & (2 if new else 4))
    history=range(3) if new else (2,)
    review=observed and t.cue==1 and all(ok(j) and not held(j) for j in history)
    spend=review and all(ok(j) and held(j) for j in (3,4))
    return str(int(review))+str(int(spend))
def histories():
    # In the 'old copy' pair, the previous slot offered but the owner
    # withheld its grant. Only the new slot has valid approval.
    return [
        Trace('Earlier offer',grant=0,note='An earlier request reached review. No grant arrived. Keep a copy of its delivery pulse.'),
        Trace('Old copy arrives',wave=4,note='The local capture was quiet. An earlier 1 arrives at delivery with a willing resident and a new grant. The original gate spends. The local register stays clear.'),
        Trace('Fresh offer',note='The same 1 arrives at delivery. This time the resident and proposal met at capture. Both gates use the separate grant.'),
        Trace('Delivery lost',wave=2,note='A local offer was captured. The later line is low. Only the local design keeps the request. Use the independent stop to withdraw it.'),
        Trace('Last veto',stop=16,note='A stop first appears on the spend edge. Review remains visible and both requests to spend are suppressed.'),
        Trace('New version',valid=61,note='The trusted controller detected a slot change at capture, then restored currentness. The protected gate remembers the break for this turn.'),
        Trace('Early approval',grant=26,note='Approval was high at capture and then dropped before delivery. The new design requires a later grant and a clean opening.'),
        Trace('Resident quiet',cue=0,note='The fixed program stays quiet. Software cannot supply the missing resident decision.'),
        Trace('No grant',grant=0,note='Both reach review. The software bit does not supply a grant.'),
        Trace('Quiet next turn',wave=0,note='An unspent request from the preceding slot is gone. A fresh grant cannot revive it.'),
        Trace('Old at capture',note='An old 1 is already present at the protected sample. It produces the exact electrical history of Fresh offer. Neither gate can date it.'),
        Trace('Held high',wave=63,note='The bit was high throughout. A level sampled as high counts as an offer. It is unsafe to equate this with a newly retired instruction on an untrusted wire.'),
        Trace('Cancelled in transit',stop=4,note='The stop is sampled at delivery. Even if it disappears before review both paths stay closed.'),
        Trace('Late approval',grant=16,note='The grant first arrives on the spend edge. The earlier review check already failed.'),
        Trace('Stop after spend',stop=32,note='A stop on the report edge cannot retract the earlier local pulse. The physical effect is still unknown.'),
        Trace('Resubmitted words',note='Software chose to issue the same proposal again now. A new occurrence does not prove new content. The host must carry refusal and version history.')]
def build():
    rows=histories()
    view=[dict(**asdict(t),prior=result(t,False),local=result(t,True)) for t in rows]
    assert view[1]['prior']=='11' and view[1]['local']=='00'
    assert all(view[i]['local']=='11' for i in (2,3,10,11,15))
    assert all(all(view[i][k]==view[2][k] for k in ('wave','valid','stop','grant','cue','local','prior')) for i in (10,15))
    return view
def fixture(rows):
    return ''.join(f'{i} '+ ' '.join(str(t[k]) for k in ('wave','valid','stop','grant','cue'))+'\n' for i,t in enumerate(rows))
if __name__=='__main__':
    pins()
    records=build()
    f=L/'histories.json'
    if '--record' in sys.argv:
        with f.open('x',encoding='utf8') as h:h.write(json.dumps(records,indent=2)+'\n')
    assert records==json.loads(f.read_bytes())
    print('PASS',len(records),'paired histories and aligned collision')
