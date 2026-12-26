"""Independent cut sweep, power recovery and label discrimination tests."""
from span import HERE,prepare,require,run,frames
from pathlib import Path
import json,tempfile,shutil,sys

def sweep(tmp):
    files=prepare(tmp)
    for target,tokens in zip(("quiet","ask"),frames()):
        (tmp/(target+".mem")).write_text("".join(f"{n:03x}\n" for n in tokens),encoding="ascii")
    shutil.copyfile(HERE/"seam_tb.sv",tmp/"seam_tb.sv")
    run(tmp,"iverilog","-g2012","-Wall","-s","seam_tb","-o","sim",*files,"seam_tb.sv")
    lines=run(tmp,"vvp","sim",timeout=200).splitlines()
    def extract(prefix):
        return [[int(x) for x in s.split()[1:]] for s in lines if s.startswith(prefix+" ")]
    totals=extract("PASS")
    counts=4*2*2*sum(43+a+b for a in [0,2] for b in [0,3])
    require(totals==[[counts,counts,36*64,38,16*14]],"coverage")
    comparison=extract("CONTROL")
    require(comparison==[[mode,0xa21,0x200a21,mode,1-mode] for mode in range(2)],"alias")
    views=extract("SNAP")
    reboot=extract("BOOT")
    require(len(views)==len(reboot)==4*2*43,"visible histories")
    for ix,(pre,post) in enumerate(zip(views,reboot)):
        a,t=divmod(ix,43);seam,question=divmod(a,2)
        base=[0,1,32767,65534][seam]
        g=base+(t>=2)
        slot=15 if t<2 else int(t>=5)
        raw=0x1420+2*(15-slot if g%2 else slot)
        require(pre==[seam,question,t,g,raw,0x1420+2*slot,int(7<=t<35),
                      int(question and t>=38),int(t>=2),int(t>=5)],("cut",pre))
        require(post==[seam,question,t,1+int(t>=5),1,1],("restart",post))
    print("PASS protected and low-only control",comparison,flush=True)
    print("PASS cut schedules, stale, pre-cut, stops and changed events",totals[0],flush=True)
    return dict(counts=totals[0],comparison=comparison,cuts=views,boots=reboot)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="ember-restart-") as t:
        result=sweep(Path(t))
    if len(sys.argv)>1:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)
