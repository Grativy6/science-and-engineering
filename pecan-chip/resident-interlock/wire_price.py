"""Price the two endpoints separately. Test the width lower bound on measured continuations."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json,re,sys,tempfile
from wire_run import wire
from wire_check import WIDTH,LABEL,SHIFT,need,setup,execute,sha,save

def signatures():
    rows=SHIFT/"preview-01/surface1/test-0-0.txt"
    table=[[None]*12 for _ in range(64)]
    for line in rows.read_text().splitlines():
        if line.startswith("suffix "):
            i,j,extra,v=map(int,line.split()[1:])
            need(v in (0,1<<i) and table[j][2*i+extra] is None,line)
            table[j][2*i+extra]=int(bool(v))
    need(all(None not in r for r in table),"suffix coverage")
    result=[]
    for target in [None,*range(6)]:
        cols=list(range(12)) if target is None else [2*target,2*target+1]
        sig=[tuple(row[c] for c in cols) for row in table]
        reps={s:sig.index(s) for s in sig}
        need(len(reps)==(8 if target is None else 3),target)
        examples=[]
        for a,b in combinations(reps,2):
            k=next(i for i in range(len(cols)) if a[i]!=b[i])
            stop,start=(reps[a],reps[b]) if b[k] else (reps[b],reps[a])
            c=cols[k]
            need(table[stop][c]==0 and table[start][c]==1,c)
            examples.append([stop,start,c//2,c%2])
        codes=[0,1,3] if target is None else [2,4]
        widths={}
        for kind in codes:
            ref=0 if target is None else 1<<target
            words=[wire(kind,j,ref) for j in range(64)]
            distance=min((x^y).bit_count() for i,x in enumerate(words)
                         for j,y in enumerate(words) if sig[i]!=sig[j])
            need(distance==(2 if kind in (3,4) else 1),kind)
            widths[LABEL[kind]]=dict(min_distance=distance,width=WIDTH[kind])
        # Pair the code cube across bit zero. Different continuations forbid
        # choosing both endpoints of any edge. For a single sampled symbol,
        # the maximum number of independent classes is 2**(w-1).
        minimum=1+(len(reps)-1).bit_length()
        need(WIDTH[codes[-1]]==minimum,target)
        result.append(dict(target=target,classes=len(reps),witnesses=examples,minimum=minimum,codes=widths))
    return dict(pin=sha(rows),cases=result)

def receiver(d):
    original=(d/"review.sv").read_text()
    head=original[original.index("module review #"):original.index(");")+2]
    for old,new in [
        ("module review #(parameter integer CLOCKS","module wire_controller #(parameter integer KIND=3,W=4,CLOCKS"),
        ("input wire [5:0] policy,withdraw,seen,","input wire [5:0] policy,withdraw,\n    input wire [W-1:0] packet,")]:
        need(head.count(old)==1,old)
        head=head.replace(old,new)
    (d/"controller.sv").write_text(head+"""
    wire [5:0] seen;
    wire ok;
    wire_rx #(.KIND(KIND),.W(W)) receiver(packet,show,seen,ok);
    review #(.CLOCKS(CLOCKS),.STYLE(STYLE),.FAULT(FAULT)) controller(.panel_ok(panel_ok && ok),.*);
endmodule
""")
def price(d,files,mod,k):
    s=f"""read_verilog -sv {' '.join(files)}
chparam -set KIND {k} -set W {WIDTH[k]} {mod}
synth -top {mod} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json"""
    log=execute(d,"yosys","-Q","-T","-p",s)
    m=json.loads((d/"mapped.json").read_bytes())["modules"][mod]
    need(len(m["ports"]["packet"]["bits"])==WIDTH[k],"port")
    n=Counter(v["type"] for v in m["cells"].values())
    need(not any(a.startswith("$") for a in n),"unmapped")
    area=re.search(r"Chip area for module [^:]+: ([\d.]+)",log)
    need(area or not n,"area")
    return dict(area=float(area[1]) if area else 0,cells=sum(n.values()),
                ff=sum(num for key,num in n.items() if key.startswith("DFF")))
def main(out):
    sig=signatures();rows=[]
    with tempfile.TemporaryDirectory(prefix="return-width-") as wd:
        d=Path(wd)
        files=setup(d,[])+["controller.sv"]
        receiver(d)
        for rev in (False,True):
            names=list(reversed(files)) if rev else files
            for k,name in enumerate(LABEL):
                a,b=(price(d,names,mod,k) for mod in ("wire_tx","wire_controller"))
                total={f:round(a[f]+b[f],3) for f in a}
                rows.append(dict(reversed=rev,link=name,width=WIDTH[k],tx=a,rx=b,total=total))
                print(name,rev,total,flush=True)
        save(out,dict(inputs={f:sha(d/f) for f in files},library=sha(d/"cells.lib"),
                      abc=sha(d/"usr/bin/berkeley-abc"),signatures=sig,costs=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
