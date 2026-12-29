"""PECAN adapter, serial lab profile. The kernel remains advisory throughout."""
from memory import Book,Candidate,classify,asdict,dataclass
from kernel import *
from memory import SUBJECT,AMBER

@dataclass(frozen=True)
class Bound:
    turn:int
    candidate:Candidate
    model:str=TAG
    endpoint:str=AMBER
    policy:str=SCHEMA
    unit:str='demo-unit'
    version:int=1

@dataclass(frozen=True)
class Permit:
    slot:Bound
    issuer:str
    token:str
    expires:int

class Bridge:
    def __init__(self,book):
        self.book=book
        self.live=None

    def capture(self,slot,observation):
        b=self.book
        need(self.live is None,'only one slot')
        b.reload()
        need(type(slot) is Bound and type(slot.candidate) is Candidate,'invalid host binding')
        need(observation==dict(turn=slot.turn,tag=TAG,pc=0,retired=1,request=1),'missing retirement')
        need(slot.model==TAG and slot.endpoint==AMBER and slot.policy==SCHEMA and slot.unit=='demo-unit',
             'slot not bound to local circuit')
        # A fresh occurrence and a repeated candidate have separate identities.
        occurrence=dict(kind='retired',account=b.account.account_id,**observation)
        event=freeze(occurrence)
        need(event not in b.events,'repeated observation')
        c=slot.candidate
        need(all(type(v) is str for v in asdict(c).values()),'untyped candidate')
        request=b.db.put_object(asdict(c))
        binding=b.db.put_object(asdict(slot))
        obs=b.db.put_object(occurrence)
        need(obs==event,'object mismatch')
        match=classify(c)
        known=match in ('BOUND','COMPONENT')
        previous=b.last if known else None
        exact=bool(previous and previous['proposal']==request)
        if not known:relation=match
        elif previous and exact:relation='EXACT'
        elif previous:relation='SAME_EFFECT'
        else:relation='FIRST_REVIEW_LINE'
        # The no-history shadow run is a control, never an alternate ingress.
        plain=shadow(b.account,event,slot.turn,b.tip,known=known)
        decision=shadow(b.account,event,slot.turn,b.tip,deny=bool(b.active and known),known=known)
        gate=known and not b.active and decision.route.value=='ADMIT'
        lineage=dict(kind='PECAN local refusal comparison',schema=SCHEMA,occurrence=event,
            binding=binding,proposal=request,prior_candidate=previous['proposal'] if previous else None,
            prior_refusal=previous['receipt'] if previous else None,active=bool(previous and b.active),
            possible_conflict=b.active['receipt'] if b.active and not known else None,
            exact_candidate=exact,comparison=relation,form=match,subject=SUBJECT if known else None,
            delta=b.delta if previous and not b.active else None,
            scope='all amber light commands in this connector',uncertain=not known,
            raw_route=plain.route.value,route=decision.route.value,verdict_ref=decision.decision_id,
            advisory_only=True,execution_authority=decision.authority,slot_current=bool(gate))
        # Store actual native decisions as canonical objects. Receipt identities
        # of this adapter are separate from the router's decision IDs.
        lineage['shadow_object']=b.db.put_object(decision.model_dump(mode='json'))
        lineage['control_object']=b.db.put_object(plain.model_dump(mode='json'))
        rid=b.evidence('retired-offer',event,lineage,decision.route.value)
        b.events.add(event)
        self.live=(slot,event,request,bool(gate),rid)
        return dict(lineage,receipt=rid)

    def panel(self,review,refuse=False,permit=None,veto=False,current=None,late_refusal=False):
        b=self.book
        need(self.live is not None and not hasattr(self,'controls'),'one response per retirement')
        b.reload()
        slot,event,request,eligible,receipt=self.live
        need(bool(review)==eligible,'unexpected gate response')
        need(not refuse or (eligible and review and permit is None),'only an explicit reviewed refusal')
        need(not late_refusal or (eligible and review and not refuse and veto),'late decision must veto a live review')
        if refuse or late_refusal:b.remember_no(event,request,receipt)
        # A late, independent policy change can revoke the route before spend.
        ok=(current is None or current==slot) and not b.active and b.tip==receipt
        granted=bool(eligible and permit and type(permit) is Permit and permit.issuer==ISSUER
                     and permit.slot==slot and permit.expires>=slot.turn)
        grant_ref=None
        if granted and ok and not veto:
            grant_ref=b.db.put_object(asdict(permit))
            # Reserve this new allowance before the simulated spend. A lost
            # result stays unresolved. This does not make the lamp atomic.
            b.db.register_token(permit.token)
            try:
                granted=b.db.consume_token(permit.token,event)
            except abk.LedgerError:
                granted=False
        self.controls=(bool(granted),bool(ok),bool(veto))
        self.reason=dict(event=event,slot=receipt,explicit_no=bool(refuse or late_refusal),late_veto=bool(veto),
                         grant_ref=grant_ref,active=b.active['receipt'] if b.active else None)
        return self.controls

    def finish(self,bits):
        need(self.live is not None and hasattr(self,'controls'),'no reviewed slot')
        slot,event,request,eligible,receipt=self.live
        grant,current,stop=self.controls
        expected=str(int(eligible))+str(int(eligible and grant and current and not stop))
        need(bits==expected,'report requires reconciliation')
        record=dict(self.reason,observed=bits,effect='unknown' if bits=='11' else 'no dispatch on this path')
        self.book.evidence('gate-observation',event,record,bits)
        self.live=None;del self.controls
        return record
