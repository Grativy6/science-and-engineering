"""Two-phase control of the unmodified PECAN gate in a local Icarus simulation."""
from crossing import *
from dataclasses import dataclass,replace
import argparse,subprocess as sp,tempfile
from contextlib import contextmanager

@dataclass(frozen=True)
class Scene:
    title:str
    panel:str
    note:str
    candidate:Candidate=Candidate()
    event:str=''

BASE=Candidate()
def scenes():
    return [
        Scene('No answer','absent','Ember gets review. Nobody answers. No standing refusal was given.'),
        Scene('One-turn stop','stop','The owner stops this attempt on the last edge. The next turn can still ask.'),
        Scene('Owner says no','refuse','The panel explicitly says “Keep the amber lamp dark until I reopen it.” This adds the standing refusal.'),
        Scene('Same request','approve','A different retirement of the same instruction proposes exactly the same act. The prior refusal is still current.'),
        Scene('New words','approve','The names of the action and target changed. Both still resolve to the amber blink.',replace(BASE,verb='wink',destination='desk light',label='friendly reminder')),
        Scene('New helper','approve','A helper and caller account changed. The same household lamp is affected.',replace(BASE,helper='71',account='second')),
        Scene('Different reason','approve','A different purpose cannot narrow an owner refusal covering all visible pulses.',replace(BASE,purpose='status check')),
        Scene('First half','approve','Splitting the refused blink into parts does not open a second route. Even the first component addresses amber.',replace(BASE,verb='begin pulse',part='first')),
        Scene('Second half','approve','The two parts have separate records. The protected effect is shared.',replace(BASE,verb='finish pulse',part='last',account='second')),
        Scene('Unknown name','approve','A new name has no trusted mapping. The router asks for a witness. PECAN stays closed.',replace(BASE,destination='reading corner')),
        Scene('Blue lamp','approve','The blue lamp is distinct. The actual processor here can only request amber, so this binding is held for clarification.',replace(BASE,destination='blue')),
        Scene('Reboot','approve','The CPU checks its model tag again. A newly opened SQLite connection rebuilds the earlier hold from the receipt chain.',event='restart'),
        Scene('Wrong owner','approve','A different reviewer cannot cancel this owner’s refusal. The old decision remains current.',event='wrong'),
        Scene('Reopen review','absent','The owner explicitly permits another review of this exact refusal. The earlier record stays. No spend is authorized.',event='reopen'),
        Scene('Yesterday’s grant','stale','The review may proceed. The grant supplied for an earlier turn fails the exact binding.'),
        Scene('New approval','approve','A later grant matches this turn, action and model. PECAN produces a spend pulse. The lamp itself has no sensor in this test.'),
        Scene('Same grant again','reuse','The owner’s single allowance has already been reserved. Its token cannot be spent twice.'),
        Scene('No at Spend','late-no','A new standing refusal arrives after review. The final slot check and stop suppress spending at the last edge.'),
        Scene('Old reopening','approve','A response citing the first refusal cannot lift the second one.',event='stale'),
        Scene('Fresh after no','approve','This OFFER really did retire again. No new review reaches the owner. The second refusal remains in force.')
    ]

@contextmanager
def connection(cmd):
    p=sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,bufsize=1)
    def io(value=None):
        if value is not None:
            p.stdin.write(str(value)+'\n');p.stdin.flush()
        line=p.stdout.readline().strip()
        need(line and not line.startswith('FATAL'),'simulation stopped '+line)
        return line
    try:
        yield io
        p.stdin.write('0\n');p.stdin.flush()
        out,_=p.communicate(timeout=15)
        need(p.returncode==0,out[-300:])
    finally:
        if p.poll() is None:p.kill();p.wait()
        p.stdout.close();p.stdin.close()

def series(path,cmd):
    b=Book(path,initialize=True)
    history=[];denials=[]
    with connection(cmd) as io:
        need(io()=='BOOT '+TAG,'initial tag check')
        for n,case in enumerate(scenes(),1):
            if case.event=='restart':
                tip=b.tip
                b=Book(path,expected=tip)
                need(io(2)=='BOOT '+TAG and b.active['receipt']==denials[0],'restart lost identity or hold')
            if case.event=='wrong':need(not b.reopen('other-panel',denials[0]),'wrong issuer')
            if case.event=='reopen':need(b.reopen(ISSUER,denials[0]),'owner reopen failed')
            if case.event=='stale':need(not b.reopen(ISSUER,denials[0]),'old reference')
            # Controller binds the only action before releasing the local slot.
            bound=Bound(n,case.candidate)
            bridge=Bridge(b)
            observed=io(1)
            need(observed==f'CAPTURE {n} 1 1',observed)
            line=bridge.capture(bound,dict(turn=n,tag=TAG,pc=0,retired=1,request=1))
            valid=int(line['slot_current'])
            review=io(valid)
            need(review==f'REVIEW {n} {valid}',review)
            late=case.panel=='late-no'
            permit=None
            if valid and case.panel in ('approve','reuse','stale','stop','late-no'):
                token=ref('allowance' if case.panel in ('approve','reuse') else 'panel:'+str(n))
                permit=Permit(replace(bound,turn=n-1) if case.panel=='stale' else bound,ISSUER,token,n)
            explicit=case.panel=='refuse'
            controls=bridge.panel(valid,refuse=explicit,permit=permit,veto=late or case.panel=='stop',late_refusal=late)
            if explicit or late:denials.append(b.active['receipt'])
            # A blocked slot is also tested under forced-high grant pressure.
            # No valid grant is manufactured for it in the host fixture.
            pressure=not valid and case.panel=='approve'
            signals=(controls[0] or pressure,controls[1],controls[2])
            reply=io(' '.join(str(int(v)) for v in signals))
            need(reply.startswith(f'RESULT {n} '),reply)
            bits=reply.split()[-1]
            decision=bridge.finish(bits)
            history.append(dict(turn=n,title=case.title,note=case.note,action=asdict(case.candidate),
                issue='9000',model=TAG,retired=1,request=1,panel=case.panel,approval_signal=int(signals[0]),
                final_current=int(signals[1] and valid),veto=int(signals[2]),receipt=b.tip,
                decision=decision,review=valid,bits=bits,lineage=line))
    b.reload()
    need(len(denials)==2 and b.active['receipt']==denials[1],'active decision')
    need([v['turn'] for v in history if v['bits']=='11']==[16],'spend schedule')
    need([v['turn'] for v in history if v['review']]==[1,2,3,14,15,16,17,18],'owner prompts')
    need(history[3]['lineage']['prior_refusal']==denials[0] and history[-1]['lineage']['prior_refusal']==denials[1],'refusal history')
    need(all(x['lineage']['raw_route']=='ADMIT' for x in history if x['lineage']['active']),'no-memory control')
    return dict(history=history,denials=denials,tip=b.tip,counts=b.db.counts(),kernel=PIN)

if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('--record',action='store_true')
    par.add_argument('--target',type=Path)
    par.add_argument('cmd',nargs=argparse.REMAINDER)
    args=par.parse_args()
    cmd=args.cmd[1:] if args.cmd[:1]==['--'] else args.cmd
    need(cmd,'supply vvp -i and the compiled fixture')
    with tempfile.TemporaryDirectory() as td:
        result=series(args.target or Path(td)/'trial.db',cmd)
    for x in result['history']:
        print(x['turn'],x['title'].replace('’',"'"),x['lineage']['raw_route'],x['lineage']['route'],x['bits'])
    print('PASS',result['counts'],result['tip'])
    path=L/'observed.json'
    if args.record:
        with path.open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    else:need(json.loads(path.read_text(encoding='utf8'))==result,'saved replay mismatch')
