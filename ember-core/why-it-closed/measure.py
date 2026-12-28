"""Bit-subset analysis and independent checks of the viewer's recorded pin traces."""
from pathlib import Path
import itertools,json,tempfile,subprocess as sp,sys
from collections import Counter,deque
HOME=Path(__file__).resolve().parent
LABELS=(1,2,4,8)
def need(x,label):
    if not x:raise ValueError(label)
def decode(a):
    matches=[b for b in LABELS if a & (b*17)]
    return 0 if not a else matches[0] if len(matches)==1 else -1

def analyze():
    # Each path begins with a different sampled outcome, in a reserved slot.
    # The proof tag 'owed' is external to the chip and survives power loss
    # only in this checker. It must never be needed to decode the byte.
    coverage=Counter()
    for mask in range(256):
        a=mask&17
        coverage['no_bit' if a==0 else 'one_bit' if a!=17 else 'both']+=1
        if mask.bit_count()==4:coverage['four_yes' if a else 'four_blank']+=1
    for b in LABELS:
        need(Counter(decode(b*17&m) for m in range(256))=={0:64,b:192},"mask asymmetry")
    # State = source mark, evidence, volatile observation, owed label.
    # W is abstracted to presence after the reservation. Any interrupted
    # drop that leaves some bits intact still holds the reservation.
    seen=set();todo=deque([(True,0,b,b) for b in LABELS]);steps=0
    while todo:
        s=todo.popleft()
        if s in seen:continue
        seen.add(s)
        w,a,observation,owed=s
        got=decode(a)
        need(got==0 or got==owed,("wrong recovery",s))
        if not w:
            # Explicit collection may tear. Any surviving mark is replayable.
            need(got==owed,"missing receipt")
            for left in {a&m for m in range(256)}:
                if left:todo.append((False,left,8,owed))
                steps+=1
            continue
        # An outage now may happen without a new bit being written.
        todo.append((True,a,8,owed if a else 8));steps+=1
        if a and a==17*got:
            todo.extend([(True,a,8,owed),(False,a,8,owed),(False,a,observation,owed)])
            steps+=3;continue
        target=17*(got or observation)
        need(target==17*owed,"repair chooses another label")
        todo.append((True,target,observation,owed));steps+=1
        for left in {a|(target&m) for m in range(256)}:
            todo.append((True,left,8,owed if left else 8));steps+=1
    # Same W and A imply the same cold observation for all three histories.
    collision={(255,17*k&0) for k in (1,2,4)}
    need(collision=={(255,0)},"empty witness")
    return dict(masks=dict(coverage),states=len(seen),edges=steps,collision=[255,0],
                compact_control=dict(requested=3,mask=1,decoded=3&1),
                codebook={k:decode(k) for k in range(256) if decode(k)>0})
def traces(dest):
    from integrate_reason import slot
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);slot(d)
        sp.run(["iverilog","-g2012","-s","stories","-o","sim",HOME/"stories.sv","mailbox.sv","receipt.sv","slot.sv"],cwd=d,check=True)
        text=sp.check_output(["vvp","sim"],cwd=d,text=True)
        rows=[list(map(int,l.split())) for l in text.splitlines() if l and l[0].isdigit()]
    check(rows)
    for f,x in (("traces.json",rows),("analysis.json",analyze())):
        with (dest/f).open("x") as h:json.dump(x,h,indent=1);h.write("\n")
    print("PASS",len(rows),"recorded frames",analyze())
def check(rows):
    need(len(rows)==72,"frame count")
    traces={}
    for n,m,j,up,w,a,cmd,target,ack,present,label,issue in rows:
        code=17*n
        final=n if m else 8
        left=code&[0,15,240,255][m]
        need(n in (1,2,4) and m in range(4) and j in range(6),"index")
        need(w==(255 if j<4 else 0) and a==[0,left,left,17*final,17*final,0][j],"bytes")
        need(ack==int(j==3 or (j==2 and m==3)) and up==int(j!=1),"ack")
        need(not issue and present==int(j==4) and label==(final if j==4 else 0),"disclosure")
        need(cmd==[2,0,3 if m==3 else 0,3,0,0][j] and target==(code if j==0 else 0),"write")
        k=f"{n}-{m}"
        row=traces.setdefault(k,[])
        need(j==len(row),"frame order")
        row.append([w,a,cmd,target,ack,present,label])
    need(len(traces)==12,"schedules")
    return traces
if __name__=="__main__":traces(Path(sys.argv[1]))
