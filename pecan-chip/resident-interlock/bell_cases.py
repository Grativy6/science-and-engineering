"""Make explicit timing cases and all six-sample level patterns."""
from bell_root import HERE,need,change,text
from post_cases import fields
INPUTS=fields("main_ok replace part_valid finish part:2 part_data:2 turn button owner_live panel_ok sample_ok policy:6 withdraw:6 durable helper set_map back work:2 meal:2 cancel_name:2 suggestion:2 recipient:2 arm_key source:2 target:2 deny:2 contact sensor_ok relay wrong u:3 v:3 pulse:3 enrolled:8")
OUTPUTS=fields("flow:3 phase:3 situation:3 during_stop:3 ticket:2 assigned:2 ready bound listening notice launch wants send_cue resident:8 draft:8 show:6 confirm wr effects:6 journal:19 event_out:3")
NORMAL=dict(main_ok=1,owner_live=1,panel_ok=1,sample_ok=1,policy=63,durable=1,work=1,meal=2,recipient=1,enrolled=217,sensor_ok=1,contact=1,relay=1,u=4,v=1)
def bench():
    s=text(HERE/"bell_test.sv")
    for mark,pins in (("DRIVE",INPUTS),("SENSE",OUTPUTS)):
        s=change(s,mark,"{"+",".join(k for k,n in pins)+"}")
    return s
def unpack(s):
    result={};v=int(s,16)
    for k,n in reversed(OUTPUTS):
        result[k]=v&((1<<n)-1);v>>=n
    need(v==0,"output format");return result
def code(row):
    val=0
    for k,n in INPUTS:
        x=row.get(k,NORMAL.get(k,0));need(0<=x<(1<<n),k)
        val=(val<<n)+x
    return f"{val:x}"
def boot(reset=True):
    s=[("reset",dict(main_ok=0))] if reset else []
    return s+[("isolate",dict(replace=1)),("wait",{})]+[
        ("piece",dict(part_valid=1,part=i,part_data=i)) for i in range(4)]+[
        ("finish",dict(finish=1))]+[("wait",{}) for i in range(4)]+[
        ("names",dict(set_map=1)),("release",{})]
def arm(w,levels=(0,1,1,1,1,1)):
    return [("arm",dict(arm_key=1,source=1,target=w))]+[
        ("sense",dict(contact=x,relay=x)) for x in levels]
def run():
    return [(key,dict(turn=key=="call",button=key=="press")) for key in
            ("call","prepare","offer","blank","preview","press","store","verify","start","rest")]
def apply(w,rows,pos,neg,blend=0):
    return [(label,{**dict(recipient=w,helper=(i+blend)%2,suggestion=i%4,back=i%2,u=pos,v=neg),**r})
            for i,(label,r) in enumerate(rows)]
def programs(full=True):
    for w in (1,2):
        b=3-w
        for key in ("held","normal","tie","below","edge","too_soon","same","relay","lost","pulse","off","wrong","early",
                    "preload","fresh","reissue","cut","keyheld","no_vote","late","unrelated","change","no_policy","scope",
                    "veto","wrong_card","restore","helper","helper_zero","stale","repeat","owner","before","power","spent","disconnected","withdraw"):
            start=boot();h=arm(w);end=run()
            yes=key in ("normal","edge","lost","fresh","unrelated","change","restore","helper_zero","repeat","before","spent")
            paid=yes or key in ("late","power")
            pos=3 if key=="tie" else 2 if key=="below" else 4;neg=1
            held=(1,)*6
            if key in ("held","relay","pulse","preload"):h=arm(w,held)
            if key=="edge":h=arm(w,(1,1,0,1,0,0))
            if key=="too_soon":h=arm(w,(1,1,1,0,1,1))
            if key=="same":h=arm(w,(1,1,1,1,0,1))
            if key=="relay":h[1][1]["relay"]=0
            if key=="lost":
                for _,r in h:r["relay"]=1
            if key=="pulse":h[1][1]["pulse"]=5
            if key=="off":h[3][1]["pulse"]=3
            if key=="wrong":h[0][1]["source"]=2
            if key=="early":h=h[:2]
            if key=="preload":start[-1][1]["contact"]=0
            if key=="fresh":h=arm(w)+boot(False)+arm(w)
            if key=="reissue":h=arm(w)+boot(False)+[("sense",dict(contact=i>0)) for i in range(6)]
            if key=="cut":h=arm(w)+boot()
            if key=="keyheld":
                for _,r in start:r["arm_key"]=1
            if key=="no_vote":end[5][1]["button"]=0
            if key=="late":end[7][1]["pulse"]=w
            if key=="unrelated":end[7][1]["pulse"]=b
            if key=="change":
                for _,r in end[1:]:r.update(recipient=b,u=0,v=7)
            if key=="no_policy":h[3][1]["policy"]=0
            if key=="scope":h[0][1]["target"]=b
            if key=="veto":end[0][1]["deny"]=w
            if key=="wrong_card":end[5][1]["wrong"]=1
            if key=="restore":h=arm(w)+[("deny",dict(deny=w)),("up",{})]+arm(w)
            if key=="helper":pos=0;end[0][1]["helper"]=1
            if key=="helper_zero":end[0][1]["helper"]=0
            if key=="stale":
                h=arm(w,(0,0))+[("deny",dict(deny=w)),("release",{})]+arm(w,held)
            if key=="repeat":h.extend([("low",dict(contact=0)),("again",dict(contact=1))])
            if key=="owner":end[1][1]["pulse"]=4
            if key=="before":start[-3][1]["pulse"]=w
            if key=="power":end=end[:7]+[("power",dict(main_ok=0)),("off",{})]
            if key=="spent":end+=boot()+arm(w)+run()
            if key=="disconnected":end[3][1]["sensor_ok"]=0
            if key=="withdraw":h[5][1]["pulse"]=w
            yield key,w,apply(w,start+h+end,pos,neg),int(paid),int(yes),True
        if full:
            for bits in range(64):
                wave=[(bits>>i)&1 for i in range(6)]
                valid=any(not wave[i] and wave[i+1] for i in range(3))
                for u in range(8):
                    for v in range(8):
                        yes=int(valid and u>2*v+1)
                        yield "matrix",w,apply(w,boot()+arm(w,wave)+run(),u,v,bits%2),yes,yes,False
def vectors(all_items):
    s=[]
    for i,(_,_,rows,_,_,visible) in enumerate(all_items):
        s.append(f"{i} {len(rows)} {int(visible)}")
        s.extend(code(r) for _,r in rows)
    return "\n".join(s)+"\n"
