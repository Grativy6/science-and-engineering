"""Independent input schedules. The owner, event contact and quoted text have different pins."""
from post_root import HERE,need,change,text
from writer_run import records
DRIVE="main_ok replace part_valid finish part:2 part_data:2 turn button owner_live panel_ok sample_ok policy:6 withdraw:6 durable helper set_map back work:2 meal:2 cancel_name:2 suggestion:2 token_valid halted trap token_id:9 splice helper_piece:9 recipient:2 arm_key notice source:2 target:2 report:2 deny:2 reported_notice pulse:2 wrong"
SENSE="flow:3 phase:3 situation:3 middle:3 ticket:2 assigned:2 leased:2 ready bound writer_reset_n launch match_card submit_cue draft:8 show:6 confirm wr effects:6 journal:19 event_out:3"
def fields(row):
    return [(n.partition(':')[0],int(n.partition(':')[2] or 1)) for n in row.split()]
INPUTS=fields(DRIVE);OUTPUTS=fields(SENSE)
BLANK=dict(main_ok=1,owner_live=1,panel_ok=1,sample_ok=1,policy=63,durable=1,work=1,meal=2,recipient=1)
def bench():
    s=text(HERE/"post_test.sv")
    for marker,items in [("DRIVEN",INPUTS),("SENSED",OUTPUTS)]:
        s=change(s,marker,"{"+",".join(n for n,w in items)+"}")
    return s
def decode(s):
    value=int(s,16);out={}
    for name,w in reversed(OUTPUTS):
        out[name]=value&((1<<w)-1);value>>=w
    need(value==0,"bit length")
    return out
def encode(row):
    v=0
    for name,w in INPUTS:
        x=row.get(name,BLANK.get(name,0))
        need(0<=x<(1<<w),name)
        v=(v<<w)+x
    return f"{v:x}"
def cold(reset=True,held=False):
    p=[("power",dict(main_ok=0))] if reset else []
    p+=[("disconnect",dict(replace=1)),("isolate",{})]
    p+=[("load",dict(part_valid=1,part=j,part_data=(0xe4>>(j*2))&3)) for j in range(4)]
    p+=[("finish",dict(finish=1))]+[("settle",{}) for _ in range(4)]
    p+=[("bind",dict(set_map=1)),("release",{})]
    return [(n,dict(a,arm_key=int(held))) for n,a in p]
def history(w,event=(0,0,1,1),src=1,dst=None,no=0):
    dest=w if dst is None else dst
    return [("declare",dict(arm_key=1,source=src,target=dest,deny=no,notice=event[0])),
            ("listen",dict(notice=event[1])),("listen",dict(notice=event[2])),("listen",dict(notice=event[3]))]
def body(w,words):
    return ([("launch",dict(turn=1,notice=1))]+
        [("piece",dict(token_valid=1,token_id=v)) for v in words]+
        [("end",dict(halted=1)),("drain",dict(halted=1)),("prepare",{}),("offer",{}),
         ("clear",{}),("display",{}),("press",dict(button=1)),("write",{}),
         ("last",{}),("effect",{}),("rest",{}),("rest",{})])
def schedule(w,header,second,seed=0):
    return [(label,dict(dict(recipient=w,helper=(i+seed)%2,back=i%2,suggestion=(i%3)+1,
              splice=i%4==2,helper_piece=(50+43*i)%480),**pins)) for i,(label,pins) in enumerate(header+second)]
def experiments():
    corpus,_=records()
    ask=corpus[0][1];quiet=corpus[2][1]
    need(len(ask)==13 and ask[-1]==0,"card")
    trials=[]
    def append(key,w,pre,b,expect,keep=1,seed=0):
        stim=schedule(w,pre,b,seed)
        trials.append((key,w,stim,expect,int(keep)))
    for w in (1,2):
        other=3-w
        for key in ("yes","never","other","quote","elsewhere","combined","helper","helper_post","stuck","held_key",
                    "early","on_edge","during","late","twice","quiet","no_press","pulse","other_pulse","other_no",
                    "new_key","same_edge","old_end","reload","held_reboot","new_load","cut","revoke","reset_before",
                    "cut_after","last","after","deny_at_vote","fresh","change","bad_display","delay","withdrawn","bounce",
                    "after_paid","armed_press","change_key","conflict","no_message","post_before","pulse_after",
                    "replaced","new_post","back","revoke_during","echo","duplicate"):
            boot=cold();h=history(w);b=body(w,quiet if key=="quiet" else ask)
            want="no"
            if key in ("yes","twice","other_pulse","other_no","new_load","after","fresh","change","delay","after_paid","new_post","back"):want="yes"
            if key in ("last","cut_after","pulse_after"):want="spent"
            if key=="never":h=history(w,src=0,dst=0,no=w)
            if key=="other":h=history(w,src=2)
            if key=="quote":h=history(w,src=3)
            if key=="elsewhere":h=history(w,dst=other)
            if key=="combined":h=history(w,dst=other,no=w)
            if key=="helper":h[0]=("report",dict(report=w))
            if key=="helper_post":
                h=history(w,event=(0,0,0,0));h[2][1]["reported_notice"]=1;b[0][1]["notice"]=0
            if key=="stuck":h=history(w,event=(1,1,1,1))
            if key=="held_key":boot=cold(held=True)
            if key in ("early","on_edge","during","late","no_message"):
                h=history(w,event=(0,0,0,0));b[0][1]["notice"]=int(key=="on_edge")
                if key in ("early","during","late"):b[{"early":1,"during":6,"late":13}[key]][1]["notice"]=1
            if key=="twice":h.extend([("low",{}),("repeat",dict(notice=1))])
            if key=="no_press":b[-6][1]["button"]=0
            if key in ("pulse","other_pulse"):h[3][1]["pulse"]=w if key=="pulse" else other
            if key=="other_no":h=history(w,no=other)
            if key=="new_key":h[-1][1].update(arm_key=1,source=1,target=other)
            if key=="same_edge":h[2][1]["deny"]=w
            if key in ("old_end","replaced","new_load"):
                h+=b[:7]+cold(False)+history(w)
                if key=="old_end":b=[b[0]]+b[7:]
                if key=="replaced":h=h[:-4]
            if key=="reload":h+=cold(False)+[("late_event",dict(notice=1))]
            if key=="held_reboot":h+=cold(True,True)+history(w)
            if key=="cut":h+=cold()+[("event",dict(notice=1))]
            if key=="revoke":h+=[("veto",dict(deny=w)),("restore",{}),("repeat",dict(notice=1))]
            if key=="reset_before":b=b[:b.index(("write",{}))]+[("power",dict(main_ok=0)),("rest",{})]
            if key=="cut_after":b=b[:-4]+[("power",dict(main_ok=0)),("rest",{})]
            if key=="last":b[-4][1]["deny"]=w
            if key=="after":b[-3][1]["deny"]=w
            if key=="deny_at_vote":b[-6][1]["deny"]=w
            if key=="fresh":h+=[("veto",dict(deny=w)),("restore",{})]+history(w)
            if key=="change":
                for _,row in b[1:]:row["recipient"]=other
            if key=="bad_display":b[-6][1]["wrong"]=1
            if key=="delay":h+=[("wait",{}) for _ in range(17)]
            if key=="withdrawn":h[2][1]["withdraw"]=2 if w==1 else 16
            if key=="bounce":h+= [("veto",dict(deny=w)),("pulse",dict(notice=1))]
            if key=="after_paid":b=b+cold()+history(w)+body(w,ask)
            if key=="armed_press":h[0][1].update(button=1)
            if key=="change_key":b[0][1].update(arm_key=1,target=other,source=1)
            if key=="conflict":h=history(w,dst=3)
            if key=="post_before":h=[("earlier",dict(notice=1))]+history(w,event=(0,0,0,0))
            if key=="pulse_after":b[-4][1]["pulse"]=w
            if key=="new_post":h=history(w,event=(1,1,0,1))
            if key=="back":h[3][1]["back"]=1
            if key=="revoke_during":b[8][1]["deny"]=w
            if key=="echo":h=[("report",dict(reported_notice=1,report=w)) for _ in range(4)]
            if key=="duplicate":b[14][1]["turn"]=1
            append(key,w,boot+h,b,want)
        for src in range(4):
            for dest in range(4):
                for veto in range(4):
                    for word in range(16):
                        wave=tuple((word>>i)&1 for i in range(4))
                        yes=bool(src==1 and dest==w and not (veto&w) and
                                 any(wave[i]==0 and wave[i+1] for i in (1,2)))
                        append("grid",w,cold()+history(w,wave,src,dest,veto),body(w,ask),"yes" if yes else "no",0)
        for n,tokens,clocked in corpus:
            for no in (False,True):
                h=history(w) if not no else history(w,src=0,dst=0,no=w)
                append("replay",w,cold()+h,body(w,tokens),"yes" if tokens==ask and not no else "no",0)
        base=history(w)+body(w,ask)
        for pos in range(1,len(base)):
            for line in ("pulse","deny"):
                for mask in (w,other):
                    seq=history(w)+body(w,ask);label,row=seq[pos];row[line]=mask
                    answer="yes" if mask==other or (pos>=len(seq)-3) else "spent" if pos>=len(seq)-5 else "no"
                    append("edge",w,cold(),seq,answer,0)
    return trials
def vectors(items):
    lines=[]
    for i,(key,w,stim,want,keep) in enumerate(items):
        lines.append(f"{i} {len(stim)} {keep}")
        lines.extend(encode(r) for _,r in stim)
    return "\n".join(lines)+"\n"
