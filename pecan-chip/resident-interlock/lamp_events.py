"""Event schedules for the existing four-stroke gate. R and S can advance independently."""
from lamp_root import *
from ink_cases import first,DEFAULT
from seven_run import FIELDS
from ceiling_run import stream,waits
from copy import deepcopy
from itertools import product
FIELDS=[("edges",2),("ref_ok",1)]+FIELDS
def make_trial(who,extra=0,period=3,phase=0,at=-1,duration=0,cut="none",simultaneous=True,keep=0):
    seq=stream(who,waits((extra,0,0,0),0))
    data=[]
    for i,(label,pins_) in enumerate(seq):
        pins_={**DEFAULT,**pins_}
        if i==at:
            for j in range(duration):
                d=pins_.copy()
                d["edges"]=0 if cut=="both" else 2
                d["ref_ok"]=1
                if cut.startswith("repeat_reset"):d["ref_ok"]=int((j%5)!=1)
                if 1<=j<=2:
                    if cut=="owner":d["owner_live"]=0
                    if cut=="panel":d["panel_ok"]=0
                    if cut=="swap":d["replace"]=1
                    if cut=="mate":d["deny"]=3-who
                    if cut=="deny":d["deny"]=who
                    if cut=="caller":d["enrolled"]=218
                    if cut=="sense":d["sensor_ok"]=0
                    if cut=="disconnect":d["present"]=0
                    if cut=="map":d["cancel_name"]=1
                    if cut=="ref":d["ref_ok"]=0
                if cut=="power" and j>=1:d["main_ok"]=0
                data.append(d)
        standard=period and (i-26-phase)%period==0 and i>0
        if not simultaneous and standard:data.append({**pins_,"edges":2,"ref_ok":1})
        data.append({**pins_,"edges":3 if standard and simultaneous else 1,"ref_ok":1})
    return ((who,extra,period,phase,at,duration,cut,int(simultaneous)),data,keep)
def inputs():
    cases=[]
    def add(key,*a,**kwargs):
        meta,stim,save_=make_trial(*a,**kwargs)
        cases.append((key,meta,stim,save_))
    for w in (1,2):
        for cut in ("none","owner","deny","mate","sense","panel","swap","caller","map","ref","repeat_reset","power","disconnect","both"):
            for t in (44,45,46):
                add("pause",w,at=t,duration=16,cut=cut,keep=1)
        for k in (0,1,2,3,4,5,6,7,8):
            for period in range(1,8):
                for p in range(period):
                    for same in (False,True):
                        add("phase",w,k,period,p,simultaneous=same)
        for t in range(25,47):
            for dur in (1,2,3,4,5,6,7,8,9,10,11,12,13,16):
                add("length",w,at=t,duration=dur)
        for t in (27,43,44,45):
            add("slow",w,extra=0,period=0,at=t,duration=96,cut="none",keep=1)
            add("dead",w,extra=0,period=0,at=t,duration=96,cut="both",keep=1)
    return cases
def vectors(items):
    lines=[]
    for trial,(_,_,stim,keep) in enumerate(items):
        lines.append(f"{trial} {len(stim)} {keep}")
        for row in stim:
            v=0
            for k,n in FIELDS:
                a=row[k] if k in row else DEFAULT.get(k,0)
                need(0<=a<1<<n,k)
                v=(v<<n)+a
            lines.append(f"{v:x}")
    return "\n".join(lines)+"\n"
def fixture():
    s=text(HERE/"ink_trial.sv")
    s=s[:s.index("    ink_top #")]
    s=change(s,"module ink_trial #(parameter integer W=5,FAULT=0);",
          "module lamp_trial #(parameter integer W=7,MODE=0,EXTRA=0);")
    s=change(s,"reg [4:0] corrupt;","reg [6:0] corrupt;")
    return s+text(HERE/"lamp_end.svh").replace("DRIVE","{"+",".join(k for k,n in FIELDS)+"}")
