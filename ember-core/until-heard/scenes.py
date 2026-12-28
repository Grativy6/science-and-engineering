"""Make event-by-event panels from the same reference checked against the RTL."""
from model import *
import itertools
STAGES=["Reserve the turn","At the withdrawal","Write the acknowledgment","Return the notice","Clear the receipt","Cut twice"]
RAILS=["Sender","PECAN","Both"]
MASKS=[0,60,255]

def scene(cut,loss,mask):
    rows=[]
    s=State()
    def show(title,body,p=Pins(),kind="normal"):
        o,_=edge(s,p)
        rows.append([title,body,s.w,s.a,p.writer,p.reader,o.pending,o.ack,o.ready,o.issue,kind])
    def advance(p=Pins(),stall=False):
        nonlocal s
        o,n=edge(s,p)
        s=n if stall else write(n,o.cmd)
    def blackout(op,part,place):
        nonlocal s
        lines={
            RESERVE:"The reservation was interrupted. No read had started.",
            NONE:"The volatile permission vanished. The open turn was already marked before the stop.",
            SIGN:"The reader was quiet. Power fell during PECAN’s receipt write.",
            DROP:"The receipt was durable before the sender began clearing its mark.",
            RETURN:"The sender had already cleared its mark. A partial receipt still blocks reuse."}
        if op:
            require(edge(s)[0].cmd==op,"cut outside write")
        s=restart(write(s,op,part))
        pins=Pins(writer=int(loss==2),reader=int(loss==1),grant=1)
        show("Power cut"+place,lines[op]+" The meter shows retained bytes. Neither side can act.",pins,"off")
        show("Power restored","The old grant is still held. PECAN starts closed and reads both bytes.",Pins(grant=1),"back")
    advance();advance(Pins(grant=1))
    require(s.stage==PREP,"admission")
    if cut==0:
        show("Preparing","Both records were empty. The owner gave a fresh grant. A reply remains impossible until the reservation is durable.")
        blackout(RESERVE,mask,"")
    else:
        advance();advance()
        require(edge(s)[0].issue,"no read")
        advance()
        show("Reading","The owner approved one read. The sender stored FF before the read began. A live ticket is the only reason it may continue.",kind="live")
        show("You said no","The source latch takes away the live ticket. The stored mark stays put. This step costs no memory write.",Pins(pulse=1),kind="stop")
        if cut==1: blackout(NONE,0,"")
        else:
            advance(Pins(pulse=1))
            show("Reader closed","PECAN holds the reader in reset. It still needs to observe silence.")
            advance()
            show("Silence observed","No answer or write is active. PECAN can now sign the closure. A sighting alone does not clear the sender’s mark.")
            if cut in (2,5):blackout(SIGN,mask," · 1" if cut==5 else "")
            else:
                advance()
                show("Receipt durable","Both bytes are FF. The sender can see that PECAN has closed this turn.",kind="ack")
                if cut==3:blackout(DROP,mask,"")
                else:
                    advance()
                    show("Sender cleared","PECAN keeps its receipt until the sender’s byte reads zero.")
                    blackout(RETURN,mask,"")
    again=cut==5
    for _ in range(12):
        p=Pins(grant=1)
        o,_=edge(s,p)
        require(o.veto and not o.running and not o.issue and not o.ready,"reboot bypass")
        if again and o.cmd==DROP:
            again=False
            blackout(DROP,60," · 2")
            continue
        if not s.w and not s.a:break
        advance(p)
        if o.cmd==NONE:
            show("Silence observed","PECAN has checked the closed reader again. Only a complete receipt lets the sender clear.",p)
        elif o.cmd==SIGN:
            show("Receipt durable","PECAN’s byte now reads FF. The sender can safely retire its mark.",p,"ack")
        elif o.cmd==DROP:
            require(o.ack,"erase before signature")
            show("Sender cleared","The sender has seen a full receipt. PECAN must clear its old receipt before a new grant.",p)
        elif o.cmd==RETURN:
            show("Receipt cleared","Both records are empty. The last permission is gone.",p)
    require(not again and not s.w and not s.a,"stuck")
    advance(Pins(grant=1))
    show("Old yes held","The owner control is still high. A held button cannot start a second read.",Pins(grant=1),"held")
    advance()
    show("Back to neutral","The owner released the control. The reader can accept a fresh grant. It has no permission yet.",kind="ready")
    advance(Pins(grant=1));advance();advance()
    require(edge(s)[0].issue,"new approval")
    show("New grant","A separate owner action and a new durable reservation allow one new read. The old request stayed closed.",kind="new")
    return rows

def all_scenes():
    return {f"{c}-{r}-{m}":scene(c,r,m) for c,r,m in itertools.product(range(6),range(1,4),MASKS)}

def controls():
    # A premature erase can return to idle with no receiver acknowledgment.
    s=State()
    for p in [Pins(),Pins(grant=1),Pins(),Pins(),Pins(),Pins(stop=1),Pins()]:
        o,n=edge(s,p);s=write(n,o.cmd)
    require(edge(s)[0].cmd==SIGN and s.w==255 and not s.a,"wrong start")
    bad_drop=restart(write(s,DROP))
    good=restart(s)
    require(bad_drop==State() and edge(good)[0].pending,"observation control")
    # A sender that reuses the slot before the ACK falls would let an
    # old high level impersonate the response to a second request.
    ack=write(s,SIGN)
    waiting=write(ack,DROP)
    require(edge(waiting)[0].cmd==RETURN and not edge(waiting)[0].ready,"interlock")
    fake=restart(write(waiting,RESERVE))
    require(edge(fake)[0].ack and edge(fake)[0].cmd==DROP,"old ACK control")
    # A write-on-stop design can lose all evidence before its first durable bit.
    none=restart(write(State(),RESERVE,0))
    require(none==State() and not edge(none)[0].pending,"late write")
    return dict(erase_on_quiet=list(bad_drop[-2:]),correct_after_quiet=list(good[-2:]),
                premature_reuse=list(fake[-2:]),write_only_on_stop=list(none[-2:]))

if __name__=="__main__":
    data=all_scenes()
    print(len(data),"timelines",sum(map(len,data.values())),"frames",controls())
