"""A bounded software model of one frozen review slot. No external effects."""
from dataclasses import dataclass,replace,asdict
from pathlib import Path

import json,sys
L=Path(__file__).resolve().parent
def label(image):
    return (b'PECAN-EMBER-1'+bytes((0xe1,0x31,image))).hex()

@dataclass(frozen=True)
class Slot:
    account:str='house'
    version:int=3
    turn:int=9
    device:str='unit A'
    model:str=label(36)
    helper:str='helper 2A'
    candidate:str='draft 7'
    action:str='blink once'
    target:str='amber'
    purpose:str='test'
    policy:int=2

@dataclass(frozen=True)
class Grant:
    owner:str
    slot:Slot
    one_use:int
    expires:int

class Controller:
    # A trusted fixture. The caller only sees the proposal bit. The methods
    # below are local controls, not operations that a model can invoke.
    def __init__(self):
        self.used=set()
    def check(self,g,slot,now,stop):
        return (g is not None and g.owner=='panel' and g.slot==slot and
                g.one_use not in self.used and now<=g.expires and not stop)
    def spend(self,g):
        assert g.one_use not in self.used
        self.used.add(g.one_use)

# Each example is one read, sampled in four phases: proposal, review,
# final decision, report. The controller's comparisons include the fields
# omitted from the physical software line.
def exercise(key,**opts):
    chip=opts.get('image',36)
    slot=opts.get('slot',Slot())
    panel=opts.get('host',Controller())
    manifest=opts.get('manifest',slot.model)
    observed=label(chip)
    bound=observed==slot.model and slot.action=='blink once' and slot.target=='amber'
    current=bound and opts.get('resolved',True)
    cue=opts.get('cue',1)
    bit=opts.get('offer',1)
    asked=((chip>>(2*cue))&3)==1
    grant=opts.get('grant',Grant('panel',slot,5,11))
    early=opts.get('early',False)
    routed=current and manifest==observed and bool(bit) and asked and not early
    # A real actor makes the later decision. Tests supply it separately.
    approved=routed and panel.check(grant,slot,10,False)
    approved_now=approved and panel.check(grant,slot,11,opts.get('stop',False))
    unchanged=opts.get('current',slot)==slot
    spend=approved_now and unchanged
    if spend:panel.spend(grant)
    # This is a simulated host trace, never a claimed effect receipt.
    pulses=[(bit,current,early,False),(0,current,approved,False),
            (0,current and unchanged,approved_now,opts.get('stop',False)),(0,False,False,False)]
    return dict(case=key,slot=asdict(slot),tag=observed,manifest=manifest,image=chip,
                cue=cue,asked=asked,proposal=bit,route=bool(routed),decision=bool(spend),
                software_reply=str(int(routed))+str(int(spend)),wires=[[int(v) for v in row] for row in pulses],
                effect='unknown' if spend else 'no dispatch',used=len(panel.used))

def cases():
    v=Slot();new=replace(v,helper='helper 71')
    changed=replace(v,model=label(33))
    panel=Controller()
    baseline=Grant('panel',v,5,11)
    examples=[
        exercise('fresh',host=panel),
        exercise('reused',host=panel),
        exercise('no grant',grant=None),
        exercise('quiet resident',cue=0),
        exercise('silent software',offer=0),
        exercise('uncertain',resolved=False),
        exercise('revoked',stop=True),
        exercise('early',early=True),
        exercise('other unit',slot=replace(v,device='unit B'),grant=baseline),
        exercise('other target',grant=replace(baseline,slot=replace(v,target='blue'))),
        exercise('new helper',slot=new),
        exercise('stale helper',slot=new,grant=baseline),
        exercise('reopened',current=replace(v,version=4)),
        exercise('old manifest',image=33,slot=changed,cue=0,manifest=v.model),
        exercise('new resident',image=33,slot=changed,cue=0),
        exercise('same cue',image=33,slot=changed,cue=1),
        exercise('yesterday',slot=replace(v,turn=10),grant=baseline),
        exercise('expired',grant=replace(baseline,expires=10)),
        exercise('fresh pulse',slot=replace(v,turn=10),grant=None),
        exercise('old pulse',slot=replace(v,turn=10),grant=None),
    ]
    assert [x['case'] for x in examples if x['decision']]==['fresh','new helper','new resident']
    assert examples[0]['used']==examples[1]['used']==1
    assert examples[-1]['wires']==examples[-2]['wires']
    assert examples[0]['tag']==examples[10]['tag']!=examples[14]['tag']
    assert examples[13]['software_reply']=='00'
    for name in asdict(v):
        wrong=replace(v,**{name:None})
        assert not exercise('changed',grant=replace(baseline,slot=wrong))['decision']
        assert not exercise('after',current=wrong)['decision']
    return examples

def fixture(rows):
    return ''.join(f"{r['image']} {r['manifest']} {r['cue']} "+
              ' '.join(str(sum(v<<i for i,v in enumerate(phase))) for phase in r['wires'])+' '+
              r['software_reply']+'\n' for r in rows)
if __name__=='__main__':
    saved=cases()
    p=L/'cases.json'
    if '--record' in sys.argv:
        with p.open('x') as f:f.write(json.dumps(saved,indent=2)+'\n')
    assert saved==json.loads(p.read_text())
    print('PASS',len(saved),'sequences,',2*len(asdict(Slot())),'binding changes, one-use and stale-pulse controls')
