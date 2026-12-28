from pathlib import Path
import re,sys,collections
p=Path(sys.argv[1])
text=(p/'physical.v').read_text()
driver={};nodes=collections.defaultdict(list); clocks=[]
for m in re.finditer(r'(?m)^  (\w+_X\d+) (\w+) \(([^;]+)\);',text):
    cell=m[2];kind=m[1]
    con={k:v.strip() for k,v in re.findall(r"\.(\w+)\(([^)]+)\)",m[3])}
    for k,v in con.items():
        if k=='CK':clocks.append((cell,v))
        if k not in ("Q","QN","Z","ZN","S","CO"):nodes[v].append((cell,k))
    if kind.startswith(("BUF_","CLKBUF_","INV_")):
        driver[con['ZN' if 'ZN' in con else 'Z']]=(cell,kind,con["A"])
keep={};results=collections.Counter()
for c,k in clocks:
    path=[]
    while k in driver:
        a,b,x=driver[k]
        path.append('I' if b.startswith('INV_') else 'B')
        keep[k]=(a,b,x)
        k=x
    results[(k,"".join(reversed(path)))]+=1
usage=collections.Counter()
cells=set(t[0] for t in keep.values())
for net in keep:
    for name,pin in nodes[net]:
        if name not in cells:usage[pin]+=1
print(len(clocks),results.most_common(12),collections.Counter(k[1] for k in keep.values()),usage)
# Bypass only buffers whose entire transitive fanout ends in clock pins.
assert set(usage)=={"CK"} and all(root in ("clk","quad","third","eighth") for root,_ in results)
assert all(path.rstrip("I").count("I")==0 and path.count("I")<=1 for _,path in results)
bufs=sorted(name for name,kind,prev in keep.values() if kind.startswith("BUF_"))
assert bufs and all(re.fullmatch(r"_[0-9]+_",name) for name in bufs)
(p/"clock_cells.tcl").write_text("set ck_buffers {"+' '.join(bufs)+"}\\n".replace("\\n","\n"))
(p/"clock_cones.txt").write_text(str(results)+"\n"+str(usage)+"\n"+str(len(bufs))+" clock buffers\n")