"""Finite, deterministic replay with a separate arithmetic specification."""
from itertools import product
from reader import Word,Tag,RequestEdge,Reader,unpack,active,plan,ASK,RENEW,RETIRE,PAIR,REMOVE
from backplane import need,exercise as signed
from desk import exercise as persistence


def reference(code,op,lamp=0,slot=0,tag=None,address=1,paused=False):
    # Compute directly from the binary encoding, without Word or active().
    epoch=code//4096
    mod=(code//1024)%4
    a,b=code%32,(code//32)%32
    if (epoch==0 and mod) or (not mod and a+b) or max(a,b)>30:
        return code,False,False
    if paused and op not in (REMOVE,RETIRE):return code,False,True
    if op==REMOVE:return epoch*4096,False,True
    if op==PAIR and slot:
        return (61440 if epoch==15 else 4096*(epoch+1)+1024*slot),False,True
    if not mod:return code,False,True
    x=[a,b][lamp]
    # Digit 2g-1 means open. Digit 2g means closed.
    g=(x+1)//2
    ok=op==ASK and x%2==1 and tag==(address,mod,epoch,lamp,g)
    y=x
    if op==RENEW:y=2*g+1 if g<15 else 30
    if op==RETIRE or ok:y=2*g
    return code+(y-x)*(32 if lamp else 1),ok,True


def words():
    valid=invalid=panel=active_count=misses=0
    for x in range(65536):
        w=unpack(x)
        good=reference(x,REMOVE)[2]
        need(w.code()==x and good==w.valid(),"encoding")
        if not good:
            invalid+=1
            try: plan(1,w,RENEW)
            except ValueError:continue
            raise ArithmeticError("accepted invalid encoding")
        valid+=1
        for op,lamp,slot in [(PAIR,0,i) for i in range(4)]+[(REMOVE,0,0)]+[
            (cmd,l,0) for cmd in (RENEW,RETIRE) for l in (0,1)]:
            expected=reference(x,op,lamp,slot)
            result,fire=plan(1,w,op,lamp,slot)
            need(not fire and result.valid() and result.code()==expected[0],"control")
            panel+=1
        for l in (0,1):
            t=active(1,w,l)
            if t is None:
                offer=Tag(1,w.slot,w.epoch,l,1)
                need(plan(1,w,ASK,l,offer=offer)==(w,False),"closed")
                continue
            x1,fire=plan(1,w,ASK,l,offer=t)
            need(fire and reference(x,ASK,l,tag=t)[:2]==(x1.code(),True),"valid offer")
            need(plan(1,x1,ASK,l,offer=t)==(x1,False),"duplicate")
            need(plan(1,w,ASK,l,offer=t,paused=True)==(w,False),"pause")
            active_count+=1
            for wrong in [t._replace(seat=2),t._replace(slot=t.slot%3+1),
                          t._replace(epoch=t.epoch%15+1),t._replace(lamp=1-l),
                          t._replace(grant=t.grant%15+1)]:
                need(plan(1,w,ASK,l,offer=wrong)==(w,False),"wrong field")
                misses+=1
    need((valid,invalid,panel,active_count)==(43261,22275,389349,41850),"counts")
    print("PASS",valid,"valid,",invalid,"invalid,",panel,"panel cases,",active_count,
          "ready positions and",misses,"wrong-field offers.")


def delayed():
    count=0
    # One 15-pair lifetime. Reuse the same physical key to test every epoch.
    # Test every strictly older grant against every newer one, including
    # superseded but unspent requests. The other lamp is held ready.
    for l in (0,1):
        r=Reader()
        past=[]
        for e in range(1,16):
            r.commit(1,PAIR,slot=1)
            r.commit(1,RENEW,1-l)
            for g in range(1,16):
                r.commit(1,RENEW,l)
                tag=active(1,r.word(1),l)
                need(tag==Tag(1,1,e,l,g),"grant sequence")
                origin=r.words[:]
                for earlier in past:
                    need(not r.commit(1,ASK,l,offer=earlier) and origin==r.words,"delayed")
                    count+=1
                past.append(tag)
                for cut in ("old","new","complete"):
                    copy=Reader(origin)
                    first=copy.commit(1,ASK,l,offer=tag,cut=cut)
                    copy=copy.reboot()
                    second=copy.commit(1,ASK,l,offer=tag)
                    need((first,second)==(cut=="complete",cut=="old"),"crash window")
                    need(copy.word(1).digit(1-l)==1,"other grant")
            r.commit(1,RENEW,l)
            need(r.word(1).digit(l)==30 and not active(1,r.word(1),l),"saturate grant")
        r.commit(1,PAIR,slot=1)
        need(r.word(1)==Word(15),"saturate epoch")
    need(count==50400,"late coverage")
    print("PASS",count,"earlier/later pairs, 1350 spend/reboot cases and both exhaustion stops.")


def triggers():
    t=Tag(1,1,1,0,2)
    traces=0
    for n in range(9):
        for bits in product((0,1),repeat=n):
            edge=RequestEdge()
            edge.open(t._replace(grant=1))
            edge.sample(False)   # low observed only under G1 must not arm G2
            edge.open(t)
            got=[]
            for k,b in enumerate(bits):
                edge.open(t)     # duplicate challenge
                if edge.sample(b):got.append(k)
            want=next((i for i in range(1,len(bits)) if not bits[i-1] and bits[i]),None)
            need(got==([] if want is None else [want]),"fresh low then high")
            traces+=1
    # The prior fixture's level-sensitive behavior took the held offer.
    from household import record,decide
    need(decide(record((0,0,1,0,0,0,0,0)),4).winner==2,"old behavior")
    need(traces==511,"trace population")
    print("PASS",traces,"source traces, 0 to 8 samples. Baseline would accept a held request.")


if __name__=="__main__":
    signed()
    persistence()
    words()
    delayed()
    triggers()
