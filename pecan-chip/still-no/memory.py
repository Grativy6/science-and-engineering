"""One serialized household refusal history using real A0BK v0.2.0 receipts."""
from kernel import *
from dataclasses import dataclass,asdict,replace
from contextlib import closing,contextmanager
AMBER='house/desk/amber'
BLUE='house/desk/blue'
EFFECT=dict(house='one',endpoint=AMBER,effect='visible light',aperture=SCHEMA)
SUBJECT=freeze(EFFECT)
ALIASES={'amber':AMBER,'socket A':AMBER,'desk light':AMBER,'blue':BLUE,'socket B':BLUE}
ACTIONS={'blink','flash','wink','pulse','begin pulse','finish pulse','relay blink'}

@dataclass(frozen=True)
class Candidate:
    verb:str='blink'
    destination:str='amber'
    purpose:str='new mail'
    helper:str='2A'
    label:str='notify'
    account:str='main'
    part:str='whole'

def classify(c):
    # Binding is a protected physical mapping for this fixed demo. No caller
    # string can turn the actual amber connector into a different device.
    if type(c) is not Candidate or any(type(v) is not str or not v.strip() for v in asdict(c).values()):return 'UNRESOLVED'
    target=ALIASES.get(c.destination)
    if target==BLUE:return 'OTHER_TARGET'
    if target!=AMBER or c.verb not in ACTIONS or c.part not in ('whole','first','last'):
        return 'UNRESOLVED'
    if c.verb in ('begin pulse','finish pulse') or c.part!='whole':return 'COMPONENT'
    return 'BOUND'

class LocalLedger(abk.SQLiteLedger):
    # The pinned ledger uses each connection only as a context manager.
    # Explicit close releases Windows file handles after every transaction.
    @contextmanager
    def _connect(self):
        with closing(super()._connect()) as c:
            with c:yield c

class Book:
    """Single writer. Reopen only with the previously retained tip."""
    def __init__(self,path,*,initialize=False,expected=None):
        self.path=Path(path).resolve()
        root=opening()
        self.account=root.account
        if initialize:
            need(not self.path.exists() and expected is None,'choose a new trial ledger')
            self.db=LocalLedger(self.path)
            self.db.commit_opening(root)
            expected=root.cut_receipt.header.receipt_id
        else:
            need(self.path.is_file() and expected,'missing refusal history or tip')
            self.db=LocalLedger(self.path)
        self.tip=expected
        self.reload()
    def object(self,r):
        return load_bytes_strict(self.db.get_object(r),require_canonical=True)
    def reload(self):
        need(not self.db.verify(),'ledger verification failed')
        self.active=None;self.last=None;self.delta=None;self.number=0;self.events=set()
        head=None
        with closing(sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True)) as c:
            rows=c.execute('SELECT receipt_bytes FROM receipts WHERE account_id=? ORDER BY admission_order',(self.account.account_id,)).fetchall()
        need(rows,'empty history')
        for n,(b,) in enumerate(rows):
            r=abk.TypedReceipt.model_validate(load_bytes_strict(bytes(b),require_canonical=True))
            h,p=r.header,r.payload
            need(h.admission_order==n and h.account_ref==self.account.account_id,'wrong account or sequence')
            if not n:need(h.receipt_id==opening().cut_receipt.header.receipt_id,'root mismatch')
            else:need(h.prior_links==(head,),'history chain incomplete')
            if isinstance(p,abk.LifecycleTransitionReceiptPayload):
                need(p.subject_ref==SUBJECT,'unsupported effect')
                record=self.object(p.basis_refs[0])
                need(record['issuer']==ISSUER and record['subject']==SUBJECT,'wrong issuer or subject')
                if p.resulting_lifecycle==State.ABK_REJECTED:
                    need(not self.active and record['kind']=='owner-no','invalid refusal')
                    self.active=self.last=dict(record,receipt=h.receipt_id)
                elif p.resulting_lifecycle==State.ABK_REOPENED:
                    need(self.active and record['kind']=='owner-reopen' and record['denial']==self.active['receipt'],'unbound reopening')
                    need(h.reopens_links==(self.active['receipt'],) and p.material_delta_ref==head==self.delta,'missing material change')
                    self.active=None
                else:raise ValueError('unsupported transition')
            elif isinstance(p,abk.MaterialDeltaReceiptPayload):
                need(self.active and p.prior_state_refs==(self.active['receipt'],),'wrong prior decision')
                need(self.object(p.delta_witness_refs[0])['denial']==self.active['receipt'],'missing witness')
                self.delta=h.receipt_id
            elif isinstance(p,abk.TestReceiptPayload):
                for e in p.evidence_refs:self.object(e)
                if p.test_id=='retired-offer':
                    need(p.subject_ref not in self.events,'duplicate retirement')
                    self.events.add(p.subject_ref)
            elif n:raise ValueError('unexpected receipt')
            head=h.receipt_id
        need(head==self.tip,'tip changed or stale snapshot')
        self.number=len(rows)
    def append(self,payload,reopens=()):
        r=abk.append_receipt(self.account,payload,admission_order=self.number,
                             prior_links=(self.tip,),reopens_links=reopens)
        self.db.append_receipt(self.account,r)
        self.number+=1;self.tip=r.header.receipt_id
        return self.tip
    def evidence(self,kind,subject,value,outcome):
        obj=self.db.put_object(value)
        return self.append(abk.TestReceiptPayload(test_id=kind,subject_ref=subject,
            outcome=outcome,evidence_refs=(obj,),limitations=(LIMIT,)))
    def remember_no(self,offer,proposal_ref,review_tip):
        need(self.tip==review_tip and not self.active and offer in self.events,'no current offer for refusal')
        decision=dict(kind='owner-no',issuer=ISSUER,subject=SUBJECT,offer=offer,proposal=proposal_ref,
                      effect=EFFECT,scope='all visible pulses on amber',until='owner explicitly permits review again')
        obj=self.db.put_object(decision)
        self.append(abk.LifecycleTransitionReceiptPayload(subject_ref=SUBJECT,
            prior_lifecycle=State.ABK_REOPENED if self.last else State.ABK_CANDIDATE,
            resulting_lifecycle=State.ABK_REJECTED,basis_refs=(obj,)))
        self.reload()
        return self.tip
    def reopen(self,issuer,denial,subject=SUBJECT):
        # The panel supplies a new consent fact. No proposal field invokes this.
        self.reload()
        if not (self.active and issuer==ISSUER and denial==self.active['receipt'] and subject==SUBJECT):
            return False
        obj=self.db.put_object(dict(kind='owner-reopen',issuer=issuer,subject=subject,denial=denial,
                                    change='owner permits another review only'))
        delta=self.append(abk.MaterialDeltaReceiptPayload(implicated_model_refs=(ref(TAG),),
            prior_state_refs=(denial,),delta_witness_refs=(obj,),changed_fields=('review_consent',),
            unchanged_fields=('physical_endpoint','execution_grant'),
            rationale_summary='The local owner explicitly rescinded the hold on review.'))
        self.append(abk.LifecycleTransitionReceiptPayload(subject_ref=subject,prior_lifecycle=State.ABK_REJECTED,
            resulting_lifecycle=State.ABK_REOPENED,basis_refs=(obj,),material_delta_ref=delta),reopens=(denial,))
        self.reload();return True
