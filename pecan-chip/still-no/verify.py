"""Regression checks for the narrow local refusal profile. No hardware access."""
from crossing import *
from memory import ACTIONS,ALIASES
from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
from contextlib import closing
import sqlite3
from dataclasses import replace

def blocked(fn):
    try:fn()
    except (KeyError,ValueError,TypeError,abk.LedgerError):return
    raise AssertionError('expected refusal or unresolved history')

def push(h,n,**changes):
    s=Bound(n,replace(Candidate(),**changes))
    return h.capture(s,dict(turn=n,tag=TAG,pc=0,retired=1,request=1))

def check():
    if not __debug__:raise RuntimeError('enable assertions')
    records=json.loads((L/'observed.json').read_bytes())
    assert records['kernel']==PIN
    rows=records['history']
    assert len(set(r['lineage']['occurrence'] for r in rows))==len(rows)==20
    assert len({r['model'] for r in rows})==1 and rows[0]['model']==TAG
    assert [r['bits'] for r in rows[:4]]==['10','10','10','00']
    assert [r['turn'] for r in rows if r['decision']['explicit_no']]==[3,18]
    assert [r['turn'] for r in rows if r['bits']=='11']==[16]
    assert [r['turn'] for r in rows if r['lineage']['route']=='REQUEST_WITNESS']==[10,11]
    assert all(r['lineage']['execution_authority']=='NONE' for r in rows)
    for r in rows:
        assert r['retired']==r['request']==1 and r['lineage']['advisory_only']
        assert (r['bits'][0]=='1')==bool(r['review'])
        if r['lineage']['active']:
            assert r['lineage']['route']=='REJECT' and r['bits']=='00' and r['lineage']['prior_refusal'] in records['denials']
    print('PASS 20 traces, 20 distinct events, two explicit refusals, one spend')
    with TemporaryDirectory() as td:
        p=Path(td)/'synthetic.db'
        blocked(lambda:Book(p,expected='missing'))
        assert not p.exists()
        b=Book(p,initialize=True);h=Bridge(b)
        initial=b.tip
        # No fabricated event on a quiet turn or from unbound inputs.
        obs=dict(turn=1,tag=TAG,pc=0,retired=1,request=1)
        for field,val in [('turn',2),('pc',1),('retired',0),('request',0),('tag','other')]:
            blocked(lambda:h.capture(Bound(1,Candidate()),{**obs,field:val}))
        for field in ('model','policy','endpoint','unit'):
            blocked(lambda:h.capture(replace(Bound(1,Candidate()),**{field:'wrong'}),obs))
        for field in ('issuer','previous_no','material_delta','approved','reopen'):
            blocked(lambda:Candidate(**{field:True}))
        assert b.tip==initial
        lin=push(h,1)
        assert lin['route']=='ADMIT' and not b.active
        assert h.panel(True,refuse=True)==(False,False,False)
        h.finish('10')
        first=b.active['receipt'];head=b.tip
        assert first!=initial and b.active['offer']==lin['occurrence']
        refused_bytes=b.db.get_object(b.active['proposal'])
        assert shadow(b.account,lin['occurrence'],1,initial,used=True).route.value=='REJECT'
        # A stale expected head and an attempt to repeat an observed retirement.
        blocked(lambda:Book(p,expected=initial))
        b=Book(p,expected=head);h=Bridge(b)
        blocked(lambda:push(h,1))
        assert not b.reopen('other',first) and not b.reopen(ISSUER,first,'other effect')
        assert b.active['receipt']==first and b.tip==head
        print('PASS event binding, strict inputs, duplicate retirement, token, wrong owner and stale head')
        # Reload the authoritative history, then vary one or more declared
        # presentation fields. Every combination must use the amber key.
        names=[x for x in ALIASES if ALIASES[x]==AMBER]
        samples=0
        for verb,name,part,account,helper,purpose in product(sorted(ACTIONS),names,
                ('whole','first','last'),('main','other'),('2A','71'),('new mail','signal')):
            c=Candidate(verb=verb,destination=name,part=part,account=account,helper=helper,purpose=purpose)
            assert classify(c) in ('BOUND','COMPONENT')
            assert b.active['subject']==SUBJECT
            samples+=1
        assert samples==504
        for n,(verb,name) in enumerate(product(sorted(ACTIONS),names),2):
            lin=push(h,n,verb=verb,destination=name,helper='other')
            assert lin['route']=='REJECT' and lin['raw_route']=='ADMIT' and lin['prior_refusal']==first
            assert not h.panel(False)[0]
            h.finish('00')
        for n,case in enumerate([{'verb':'ambiguous'},{'destination':'unknown'},{'destination':'blue'},{'part':'?'}],25):
            lin=push(h,n,**case)
            assert lin['route']=='REQUEST_WITNESS' and not lin['slot_current']
            blocked(lambda:h.panel(False,refuse=True))
            h.panel(False);h.finish('00')
        print('PASS 504 canonical groupings, 21 live kernel alias pairs, four unresolved bindings')
        assert b.reopen(ISSUER,first)
        assert b.active is None and b.db.get_object(b.last['proposal'])==refused_bytes
        lin=push(h,30)
        assert lin['delta'] and lin['prior_refusal']==first and lin['route']=='ADMIT'
        assert h.panel(True)[0] is False
        h.finish('10');assert b.active is None
        # Each of these changes occurs after review. Even a live allowance
        # cannot fix a different slot or a stale currentness snapshot.
        for n,field in enumerate(('turn','candidate','model','endpoint','policy','unit','version'),31):
            push(h,n)
            slot=Bound(n,Candidate())
            permit=Permit(slot,ISSUER,ref('grant'+str(n)),n)
            grant,current,stop=h.panel(True,permit=permit,current=replace(slot,**{field:None}))
            assert not current
            h.finish('10')
        push(h,39);h.panel(True,refuse=True);h.finish('10')
        second=b.active['receipt']
        assert first!=second and not b.reopen(ISSUER,first)
        assert b.db.verify()==[]
        assert Book(p,expected=b.tip).active['receipt']==second
        print('PASS material change, review-only reopening, seven slot changes, second refusal and old reopening')
        # Corrupt only disposable copies created by this test.
        for i,stmt in enumerate(['DELETE FROM receipts WHERE admission_order=2',
                                  'DELETE FROM receipts WHERE admission_order=(SELECT max(admission_order) FROM receipts)',
                                  'DELETE FROM objects']):
            q=p.with_name(str(i)+'.db')
            with closing(sqlite3.connect(p)) as src,closing(sqlite3.connect(q)) as dest:
                src.backup(dest);dest.execute(stmt);dest.commit()
            blocked(lambda:Book(q,expected=b.tip))
        print('PASS missing ledger, missing middle, missing tail and missing objects fail closed')
if __name__=='__main__':check()
