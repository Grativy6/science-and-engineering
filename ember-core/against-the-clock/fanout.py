"""Insert non-inverting fanout trees only on nets flagged by OpenSTA.
Check connectivity by collapsing the inserted buffers back to their input.
"""
import re,sys,json,hashlib
from pathlib import Path
from collections import defaultdict

pin=re.compile(r"(?m)^    \.(\w+)\(([^)\n]+)\)")
outputs={"Z","ZN","Q","QN","CO","SOUT"}

def build(root,bits,rate):
    d=root/f"{bits}x{rate}-plain"
    source=(d/"direct.v").read_text()
    if 'bench_buf_' in source or 'bench_fork_' in source:raise RuntimeError("name collision")
    before=(d/"raw.rpt").read_text()
    fail=before.split("SLEW_START")[1].split("SLEW_STOP")[0]
    drivers={}
    for name,port in re.findall(r"(?m)^(\w+)/(\w+)\s+.*VIOLATED",fail):
        if port not in outputs:continue
        m=re.search(r"(?m)^  (\w+) "+re.escape(name)+r" \(\n((?:    \..+\n)+)  \);",source)
        if not m:raise ValueError(name)
        net=dict(pin.findall(m[2]))[port].strip()
        drivers[net]=name+'/'+port
    if not drivers: raise RuntimeError("no indicated nets")
    uses=defaultdict(list)
    for m in pin.finditer(source):
        if m[2].strip() in drivers and m[1] not in outputs:
            uses[m[2].strip()].append(m.start(2))
    replace={};added=[];wires=[];trees={};up={}
    def wire():
        n="bench_fork_"+str(len(wires));wires.append(n);return n
    def buffer(x,y):
        assert y not in up
        up[y]=x
        added.append("  BUF_X2 bench_buf_"+str(len(added))+" (.A("+x+" ), .Z("+y+"));")
    for net,src in drivers.items():
        start=len(added)
        sinks=uses[net]
        if not sinks:raise ValueError(src)
        if any(k in net for k in ["clk","quad","reset_n"]):raise ValueError(net)
        leaves=[]
        for i in range(0,len(sinks),5):
            leaf=wire();leaves.append(leaf)
            for off in sinks[i:i+5]:replace[off]=leaf
        while len(leaves)>3:
            next_level=[]
            for i in range(0,len(leaves),5):
                p=wire();next_level.append(p)
                for child in leaves[i:i+5]:buffer(p,child)
            leaves=next_level
        for child in leaves:buffer(net,child)
        trees[src]=dict(name=net,sinks=len(sinks),buffers=len(added)-start)
    def new_pin(m):
        if m.start(2) not in replace:return m[0]
        return '    .'+m[1]+'('+replace[m.start(2)]+')'
    fed=pin.sub(new_pin,source)
    # Check every original cell pin, independent of edit locations.
    checked=0
    for a,b in zip(pin.finditer(source),pin.finditer(fed),strict=True):
        changed=b[2].strip()
        while changed in up:changed=up[changed]
        if a[1]!=b[1] or a[2].strip()!=changed:raise ValueError(a[0])
        checked+=1
    assert fed.count("endmodule")==1
    i=fed.index("  wire ")
    result=fed[:i]+''.join('  wire '+v+';\n' for v in wires)+fed[i:]
    result=result.replace("endmodule","\n".join(added)+"\nendmodule")
    (d/"tuned.v").write_text(result)
    info=dict(bits=bits,rate=rate,pins=checked,trees=trees,buffers=len(added),
              before=hashlib.sha256(source.encode()).hexdigest(),
              after=hashlib.sha256(result.encode()).hexdigest())
    (d/"tree.json").write_text(json.dumps(info,indent=1))
    print("PASS",bits,rate,len(trees),"driver trees",len(added),"buffers",checked,"pins")

if __name__=="__main__":
    build(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
