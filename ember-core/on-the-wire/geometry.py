"""Derive a physical map from routed DEF. Inspect every unannotated driver."""
from pathlib import Path
import base64,json,sys,re,struct,math,zlib
from array import array
from collections import Counter
from read_times import parse,need
N=224
def packed(data):return base64.b64encode(zlib.compress(data,5)).decode("ascii")
def geometry(folder):
    b,r=map(int,folder.name.split("-")[0].split("x"))
    s=(folder/"extract.log").read_text()
    record=parse(s,b,r)
    units,lx,ly,rx,ry,width,height=record["geometry"]
    path=s.split("\nTOTAL max\n")[1].split("data arrival time")[0]
    traced=set(re.findall(r"(?m)^\s*(\S+) \(net\)\s*$",path))
    sl=(folder/"slow.log").read_text()
    annot=re.search(r"Found (\d+) unannotated drivers.\n([\s\S]*?)Found (\d+) partially unannotated drivers",sl)
    need(annot is not None and int(annot[3])==0,"partial annotations")
    un={line.strip() for line in annot[2].splitlines() if line.strip()}
    need(len(un)==int(annot[1]),"missing list")
    cells=[0]*(N*N)
    metal=[0]*(N*N)
    trace=array('H');clocks=array('H');detail=array('H')
    pins=set();dummy=set();names=set();clk_count=0
    side=26*units
    left=width//2-side//2
    top=height//2-side//2
    count=Counter()
    total=Counter()
    phase=0; seg=0;vias=0;active=False
    component=re.compile(r'^\s*- (\S+) (\S+) .*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \)')
    wire=re.compile(r'^\s*(?:\+ ROUTED|NEW) metal(\d+) .*?\( (\d+) (\d+)(?: \d+)? \) \( ([\d*]+) ([\d*]+)(?: \d+)? \)')
    def scale(x):return min(65535,max(0,x*65535//width))
    need(width==height,"expected square die")
    with (folder/"layout.def").open() as f:
        for line in f:
            if phase==0:
                if line.startswith("COMPONENTS "):phase=1
            elif phase==1:
                if line.startswith("END COMPONENTS"):phase=2;continue
                m=component.match(line)
                need(m,line[:128])
                name,kind,x,y=m.groups()
                x,y=int(x),int(y)
                cells[(N-1-y*N//height)*N+x*N//width]+=1
                count[kind]+=1
                if name.startswith("clkload"):dummy.add(name)
            elif phase==2:
                if line.startswith("NETS "):phase=3
            else:
                if line.startswith("END NETS"):phase=4;break
                if line.startswith("    - "):
                    net=line.split(None,2)[1]
                    on_path=net in traced
                    clock=False
                    if on_path:names.add(net)
                    if line.endswith(" ;\n") and line.count("( ")==1:
                        fields=line.split()
                        if fields[2]=="(":pins.add(fields[3]+"/"+fields[4])
                if "+ USE CLOCK" in line:
                    clock=True;clk_count+=1
                if not ("+ ROUTED " in line or "NEW metal" in line):continue
                m=wire.match(line)
                if not m:
                    if " via" in line:vias+=1
                    else:need(" RECT " in line,("unknown DEF segment",line[:150]))
                    continue
                layer,x,y,x2,y2=m.groups()
                x,y,layer=int(x),int(y),int(layer)
                x2=x if x2=="*" else int(x2);y2=y if y2=="*" else int(y2)
                need(x==x2 or y==y2,"non-orthogonal segment")
                seg+=1
                length=abs(x2-x)+abs(y2-y)
                total[layer]+=length
                if clock or on_path:
                    z=[scale(x),scale(y),scale(x2),scale(y2),layer]
                    if clock:clocks.extend(z)
                    if on_path:trace.extend(z)
                if max(x,x2)>=left and min(x,x2)<=left+side and max(y,y2)>=top and min(y,y2)<=top+side:
                    detail.extend([min(side,max(0,v)) for v in (x-left,y-top,x2-left,y2-top)]+[layer])
                # Split long wires into sub-bin samples, conserving total length.
                n=length*N//width+1
                if n==1:
                    metal[(N-1-(y+y2)*N//(2*height))*N+(x+x2)*N//(2*width)]+=length
                else:
                    for i in range(n):
                        X=(x*2*n+(x2-x)*(2*i+1))*N//(2*n*width)
                        Y=(y*2*n+(y2-y)*(2*i+1))*N//(2*n*height)
                        metal[(N-1-Y)*N+X]+=length*(i+1)//n-length*i//n
    need(phase==4 and sum(cells)==record["cells"],"cell count")
    need(sum(metal)==sum(total.values()),"wire conservation")
    unloaded=un&pins
    unused=un-unloaded
    netlist=(folder/"physical_out.v").read_text()
    tied=set(re.findall(r'(?m)^ (?:CLKBUF|BUF|INV)_X\d+ (clkload\d+) \(\.A\([^)]+\)\);',netlist))
    unexpected=sorted(k for k in unused if k.split("/")[0] not in tied.intersection(dummy))
    need(not unexpected,("unexplained unannotated outputs",len(unexpected),unexpected[:5]))
    need(len(names)>0 and len(trace)>0 and len(clocks)>0,"map")
    need(sys.byteorder=="little","binary data order")
    graphic=dict(n=N,cells=packed(array('H',cells)),metal=packed(array('I',metal)),
                 path=packed(trace),clocks=packed(clocks),detail=packed(detail),window=side,
                 q95cells=sorted(cells)[int(N*N*.95)],q95wire=sorted(metal)[int(N*N*.95)])
    stats=dict(dbu=units,die=width/units,core=[k/units for k in [lx,ly,rx,ry]],total_cells=sum(cells),
               clock_nets=clk_count,traced=len(names),trace_missing=sorted(traced-names),
               wire_segments=seg,via_records=vias,wire_um=sum(total.values())/units,
               layers_um=[total[i]/units for i in range(1,11)],isolated_outputs=len(unloaded),unconnected_load_outputs=len(unused),
               unannotated=len(un),clock_segments=len(clocks)//5,path_segments=len(trace)//5,detail_segments=len(detail)//5)
    print(b,r,{k:v for k,v in stats.items() if k!='layers_um'},flush=True)
    (folder/"map.json").write_text(json.dumps(graphic,separators=(",",":")))
    (folder/"geometry.json").write_text(json.dumps(stats,indent=1))
if __name__=="__main__":geometry(Path(sys.argv[1]))
