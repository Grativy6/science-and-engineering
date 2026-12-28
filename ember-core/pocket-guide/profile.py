"""Compile a guide from complete public walker traces. No saved word input."""
from base import HERE,doors,old,Path,read,change,json,sys,need,both


def probe(src,bits):
    header=src/"prefix.sv"
    s=change(read(header),"    input wire [3:0] route,", """    output reg [13:0] marker, output wire [32:0] amount,
    input wire [3:0] route,""")
    logic="""    // Instrument only clean, natural boundaries between whole packets.
    always @* begin
        marker=0;
        if(head_active && head.state==head.MASK && head.mask<256)
            marker={7'd0,head.mask[7:1]};
        if(head_active && head.state==head.PERIOD && head.period<=head.max_per)
            marker={2'd1,head.m[2:0],head.period[8:0]};
        if(head_active && head.state==head.SPARE && head.ph==head.w && head.w>1 &&
           head.period==head.max_per)
            marker={2'd0,1'b1,head.m[2:0],head.w[7:0]};
        if(tray_active && trays.state==trays.FAMILY && trays.a==0 &&
           (!trays.narrow?trays.b==0:!trays.AXIS))
            marker={2'd2,1'b0,trays.p[2:0],trays.q[2:0],trays.narrow,
                    trays.narrow?trays.w[3:0]:trays.r[3:0]};
        if(crate_active && tail.state==tail.SETUP && tail.mask<256)
            marker={2'd3,2'd0,tail.w[2:0],tail.mask[7:1]};
    end
    wire [12:0] reps;
    bundle_count #(.BITS(BITS)) check_count(.item(item),.repeats(reps));
    assign amount=item.kind>=9?item.rows[32:0]:33'(item.slots)*33'(item.span)*33'(reps);
"""
    header.write_text(change(s,"    assign drained=",logic.replace("AXIS","ready_axis" if bits==32 else "second")+"    assign drained="),encoding="utf8")


def opt(p,n):
    # Minimize maximum run length at exactly n positive-weight groups.
    states={0:(0,[])}
    for _ in range(n):
        previous,states=states,{}
        for end,(stop,_,mass) in enumerate(p):
            best=None
            for start,(prior,cuts) in previous.items():
                if start>=end:break
                if p[start][2]>=mass:continue
                value=max(prior,stop-p[start][0])
                if best is None or value<best[0]:
                    best=value,cuts+[end]
            if best is not None:states[end]=best
    cost,cuts=states[len(p)-1]
    return cost,[p[j] for j in cuts]


def plan(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=doors.sources(bits,src,False)
    probe(src,bits)
    binary=old.build(tmp,bits,"walk",list(map(str,files+[HERE/"profile.cpp"])))
    paths=[[[0,0,0]] for i in range(16)]
    for line in old.run(tmp,binary).splitlines():
        i,clock,marker,mass=map(int,line.split())
        if clock>0:paths[i].append([clock,marker,mass])
    for row,expected in zip(paths,previous[bits-32]["paths"],strict=True):
        need(row[-1]==[expected["active"],0,expected["last"]+1-expected["first"]],"timing or weight")
        need(len(set(v[1] for v in row[1:]))==len(row)-1,"ambiguous mark")
    options=[]
    for n in range(2,6):
        results=[opt(p,n) for p in paths]
        peaks=[v[0] for v in results]
        print(bits,n,peaks,"worst",max(peaks),flush=True)
        options.append(dict(groups=n,peak=max(peaks),work=peaks,limits=[v[1] for v in results]))
    return dict(bits=bits,markers=sum(len(p)-2 for p in paths),options=options)

if __name__=="__main__":
    previous=json.loads(Path(sys.argv.pop(1)).read_bytes())
    both(plan)
