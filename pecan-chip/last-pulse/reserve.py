"""Constant-current envelope in uA, us, nF and mV. No device access."""
from pathlib import Path
import itertools,json,math
from fractions import Fraction as F

# E12 nominal choices. The charge and slope bounds apply to effective C.
LADDER=[n*m for m in (1,10,100) for n in (10,12,15,18,22,27,33,39,47,56,68,82)]
BASE=dict(current=500,effective=60,rail=3000,floor=2200,ohm=0.5,di=1,us=50)
def need(x,key):
    if not x:raise ValueError(key)
def size(current,effective,rail,floor,ohm,di,us):
    # Vcap(0) is the actual reservoir voltage after feed-path losses.
    # Pin V >= Vcap(0) - I*R - I*t/C. Falling slope <= I/C + R*|dI/dt|.
    r=F(str(ohm))
    f=F(effective,100)
    head=rail-floor-current*r/1000
    slew=10-r*F(str(di))
    need(min(f,head,slew,current,us)>0,"infeasible assumptions")
    charge=F(current*us,1)/head
    ramp=F(current,1)/slew
    minimum=max(charge,ramp)/f
    return dict(charge_nF=float(charge/f),ramp_nF=float(ramp/f),effective_nF=float(minimum*f),
              minimum_nF=float(minimum),first_nF=next((n for n in LADDER if n>=minimum),None))

def point(nf,p):
    if nf==0:return dict(nF=0,passes=False,voltage_mV=None,slope=None,window_us=0)
    ce=nf*p["effective"]/100
    current=p["current"]
    v=p["rail"]-p["ohm"]*current/1000
    end=v-current*p["us"]/ce
    slope=current/ce+p["ohm"]*p["di"]
    return dict(nF=nf,passes=end>=p["floor"] and slope<=10,voltage_mV=end,slope=slope,
                window_us=(v-p["floor"])*ce/current)

def check_wire(lines):
    records=[list(map(int,l.split()[1:])) for l in lines if l.startswith("wire ")]
    need(len(records)==3*87,"trace length")
    observed=[]
    for mode,label in enumerate([0x22,0x11,0x44]):
        data=[v[1:] for v in records if v[0]==mode]
        prior=[0,1,0,0,0];groups=[];pulses=[];select=[]
        for i,row in enumerate(data):
            t,cs,sck,si,done=row
            need(i==t and done==(t>=85) and not(cs and sck),"protocol")
            if prior[1] and not cs:
                groups.append([]);select.append(t)
            if not prior[1] and cs:select.append(t)
            if sck and not prior[2]:
                need(not cs and prior[3]==si and not prior[1],"data not prepared")
                groups[-1].append(si);pulses.append(t)
            if prior[2]:need(si==prior[3] or not sck,"data during high")
            prior=row
        need(select==[1,18,20,85] and pulses==list(range(2,17,2))+list(range(21,84,2)),"SCK")
        frames=[''.join(map(str,bits)) for bits in groups]
        need(frames==[f"{6:08b}",f"{0x02004200|label:032b}"],frames)
        observed.append(dict(cause=label,wire=[f"{int(b,2):0{len(b)//4}X}" for b in frames],
                             data_us=pulses[-1]/2,idle_us=select[-1]/2))
    return observed

def compute(lines):
    frames=check_wire(lines)
    p=BASE.copy();bound=size(**p)
    need(bound["first_nF"]==100 and 87<bound["minimum_nF"]<88,"floor")
    samples=[point(n,p) for n in [0,47,56,68,82,87,88,100,120,150,180,220,330,470]]
    need(not point(87,p)["passes"] and point(88,p)["passes"],"interpolation")
    need(not point(82,p)["passes"] and point(82,p)["voltage_mV"]>p["floor"],"slew control")
    need(point(100,p)["passes"] and not point(100,{**p,"current":1000})["passes"],"load control")
    need(not point(100,{**p,"rail":2500})["passes"],"recharge control")
    # Recompute limiting voltage by integrating worst current at half-us
    # boundaries for each possible loss after capture. Also use SI units.
    count=0
    for cur,eff,r,rail,t in itertools.product((220,300,500,700,1000,2000),(40,60,80,100),(0.1,0.5,1.0),(2600,3000,3300),(43,50,100)):
        spec=dict(current=cur,effective=eff,rail=rail,floor=2200,ohm=r,di=1,us=t)
        b=size(**spec)
        for cap in LADDER:
            a=point(cap,spec)
            amps=cur*1e-6;farads=cap*1e-9*eff/100
            independent=(amps*t*1e-6 <= farads*((rail-2200)/1000-amps*r)+1e-20 and
                         amps/farads+r*1000<=10000+1e-8)
            need(independent==(cap>=b["minimum_nF"]-1e-9)==a["passes"],(spec,cap))
            count+=1
    cuts=0
    for n in (47,82,100,180):
        for k in range(86):
            v0=3-.0005*.5
            for _ in range(k,100):v0-=.0005*.5e-6/(n*.6*1e-9)
            alt=point(n,{**p,"us":50-k*.5})
            need(abs(1000*v0-alt["voltage_mV"])<1e-7,"charge integration")
            if n==100:need(v0>=2.2 and alt["passes"],"earlier cut")
            cuts+=1
    rows=[dict(**s,**size(**s)) for s in [p,{**p,"current":300},{**p,"current":1000},
          {**p,"current":2000},{**p,"effective":40},{**p,"effective":80},{**p,"us":100},
          {**p,"rail":2500},{**p,"current":5500}]]
    return dict(frames=frames,model=p,ladder=LADDER,threshold=bound,samples=samples,
                controls=rows,crosschecks=count,cut_points=cuts,
                max_uA_at_100nF=min(60*(10-p["di"]*p["ohm"]),(p["rail"]-p["floor"])/(p["us"]/60+p["ohm"]/1000)))

if __name__=="__main__":
    import sys
    out=Path(sys.argv[1])
    result=compute((out/"pins.txt").read_text().splitlines())
    with (out/"reserve.json").open("x") as f:json.dump(result,f,indent=2);f.write("\n")
    print(result["threshold"],result["max_uA_at_100nF"],result["crosschecks"],result["cut_points"])
