"""Check every functional cell input and outward bit on the two mapped netlists.
Scope is the flat standard-cell syntax in these builds. No arbitrary HDL parsing.
"""
import sys,re,json,hashlib,collections
from pathlib import Path
def need(test,why):
    if not test:raise ValueError(why)
def clean(s):return s.strip().lstrip("\\").replace(" [","[")
def cells(text):
    for m in re.finditer(r"(?m)^ +([A-Za-z0-9_]+)_X(\d+) +(\S+) +\(([^;]+)\);",text):
        kind,drive,name,pins=m.groups()
        terms={p:clean(x) for p,x in re.findall(r"\.(\w+)\(([^()]*)\)",pins)}
        need(bool(terms) and len(terms)==pins.count(")"),("unparsed",name))
        yield name,kind,int(drive),terms
def port_list(s,cat):
    for n,k in re.findall(r"(?m)^ +"+cat+r" (?:\[(\d+):0\] )?(\w+);",s):
        for i in range(int(n)+1 if n else 1):
            yield k+("["+str(i)+"]" if n else "")
def record(path,ref=None):
    text=path.read_text()
    direct={};chain={};kinds=collections.Counter();drivers=set()
    for n in port_list(text,"input"):direct[n]="port."+n
    # Only these aliases are used at the circuit boundary.
    for m in re.finditer(r"(?m)^ +assign (decoded|failed|stage(?:\[\d\])?) = ([^;]+);",text):
        k,v=m.groups()
        if k=="stage":
            need(v=="section[2:0]",v)
            for i in range(3):chain[f"stage[{i}]"]=(f"section[{i}]",0)
        else:chain[k]=clean(v),0
    outputs={"Q","QN","Z","ZN"}
    total=0;dummy=0
    for name,kind,drive,pins in cells(text):
        total+=1;kinds[kind]+=1
        if kind in ("BUF","CLKBUF","INV"):
            if set(pins)=={"A"}:
                need(name.startswith("clkload"),name);dummy+=1;continue
            out="ZN" if kind=="INV" else "Z"
            need(set(pins)=={"A",out},(kind,pins))
            y=pins[out]
            need(y not in direct and y not in chain,y)
            chain[y]=(pins["A"],int(kind=="INV"))
        else:
            for pin,x in pins.items():
                if pin in outputs:
                    need(x not in direct and x not in chain,("driver",x))
                    direct[x]=name+"."+pin
    def root(x):
        inv=0
        for _ in range(200):
            if x not in chain:
                need(x in direct,("missing source",x))
                return ("!" if inv else "")+direct[x]
            x,bit=chain[x];inv^=bit
        raise ValueError("buffer cycle")
    table={} if ref is None else ref
    mismatches=[];seen=set()
    terms=0;flops=0;resized=0
    def entry(name,pattern,drive):
        nonlocal resized
        need(name not in seen,name);seen.add(name)
        if ref is None:table[name]=(pattern,drive)
        elif name not in ref or pattern!=ref[name][0]:
            if len(mismatches)<5:mismatches.append((name,ref.get(name),pattern))
        elif drive!=ref[name][1]:resized+=1
    for name,kind,drive,pins in cells(text):
        if kind in ("BUF","INV","CLKBUF"):continue
        inputs=sorted((k,root(x)) for k,x in pins.items() if k not in outputs)
        terms+=len(inputs);flops+=int(kind.startswith("DFF"))
        pattern=kind+"|"+"|".join(k+":"+x for k,x in inputs)
        entry(name,pattern,drive)
    ps=list(port_list(text,"output"))
    for p in ps:entry("out."+p,root(p),0)
    need(len(seen)==len(table) and not mismatches,("signal mismatch",len(seen),len(table),mismatches))
    return table,dict(instances=total,inputs=terms,outputs=len(ps),functional=len(seen)-len(ps),registers=flops,
                      dummy=dummy,strength_changes=resized,clock_and_signal_buffers=sum(kinds[k] for k in ("BUF","INV","CLKBUF")))
def compare(folder):
    base,old=record(folder/"physical.v")
    _,new=record(folder/"physical_out.v",base)
    need(old["instances"]==json.loads((folder/"matched.json").read_bytes())["expected"],"before count")
    need(new["instances"]==int(re.search(r"(?m)^CELLS (\d+)",(folder/"extract.log").read_text())[1]),"after count")
    need(all(old[k]==new[k] for k in ("functional","outputs","inputs","registers")),"different structure")
    print("PASS",folder.name,new,flush=True)
    return dict(before=old,after=new)
if __name__=="__main__":
    folder=Path(sys.argv[1])
    r=compare(folder)
    with Path(sys.argv[2]).open("x") as f:json.dump(r,f,indent=1)
