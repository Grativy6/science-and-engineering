"""One 96-bit guide row per original route. No changes to saved words or grant logic."""
from base import *
EDGES={32:1262,33:1113}


def pack(mass,mark):
    need(0<mass<1<<31 and 0<mark<1<<14,"entry size")
    value=(mark<<31)|mass
    for j in range(3):
        parity=((value>>(15*j))&32767).bit_count()&1
        value|=parity<<(45+j)
    return value


def words(bits):
    rows=json.loads((HERE/"image.json").read_bytes())[bits-32]
    need(len(rows)==16 and all(len(xs)==2 for xs in rows),"one row per door")
    return [pack(*a)+(pack(*b)<<48) for a,b in rows]


def ports(s):
    return change(s,"input wire [3:0] part,","""input wire [3:0] part,
    input wire load_mark,input wire [13:0] mark, output reg [13:0] at_mark,""")


def front(s,bits):
    s=ports(s[:s.index("// Sixteen private address")])
    s=change(s,"    // One final sentinel","""    always @* begin
        at_mark=0;
        if(state==MASK && mask<256)at_mark={7'd0,mask[7:1]};
        if(state==PERIOD && period<=max_per)at_mark={2'd1,m[2:0],period[8:0]};
        if(state==SPARE && ph==w && w>1 && period==max_per)
            at_mark={2'd0,1'b1,m[2:0],w[7:0]};
    end
    // One final sentinel""")
    s=change(s,"        end else if(!reset_n || !run)begin","""        end else if(reset_n && load_mark && !mark[13])begin
            subtotal<=0;cnt<=0;sum_f<=0;sum_c<=0;sum_fc<=0;
            simple_kind<=0;t<=1;mask<={24'd0,mark[6:0],1'b0};
            w<=1;ph<=0;m<=1;period<=2;
            if(mark[12])begin
                state<=PERIOD;m<={29'd0,mark[11:9]};period<={23'd0,mark[8:0]};
            end else if(mark[11])begin
                state<=SPARE;m<={29'd0,mark[10:8]};
                period<=mark[10:8]==6?42:mark[10:8]==5?210:420;
                w<={24'd0,mark[7:0]};ph<={24'd0,mark[7:0]};
            end else state<=MASK;
        end else if(!reset_n || !run)begin""")
    image="\n".join(f"        book[{i}]=96'h{v:024x};" for i,v in enumerate(words(bits)))
    return s+read(HERE/"walk.inc").replace("BUDGET",str(EDGES[bits])).replace("ROM_CONTENTS",image)+"\n"


def tray(s,bits):
    s=ports(s)
    name="ready_axis" if bits==32 else "second"
    s=change(s,"    assign finished=state==DONE;", """    always @* begin
        at_mark=0;
        if(state==FAMILY && a==0 && (!narrow ? b==0 : !AXIS))
            at_mark={2'd2,1'b0,p[2:0],q[2:0],narrow,narrow?w[3:0]:r[3:0]};
    end
    assign finished=state==DONE;""".replace("AXIS",name))
    s=change(s,"if(!reset_n || !run)begin","if(!reset_n || !run || load_mark)begin")
    return change(s,"        end else if(state==DONE)state<=DONE;","""            if(reset_n && load_mark && mark[13:12]==2)begin
                p<={29'd0,mark[10:8]};q<={29'd0,mark[7:5]};narrow<=mark[4];
                if(mark[4])w<={28'd0,mark[3:0]};
                else r<={28'd0,mark[3:0]};
            end
        end else if(state==DONE)state<=DONE;""")


def crate(s):
    s=ports(s)
    s=change(s,"    assign finished=state==DONE;", """    always @* begin
        at_mark=0;
        if(state==SETUP && mask<256)at_mark={2'd3,2'd0,w[2:0],mask[7:1]};
    end
    assign finished=state==DONE;""")
    s=change(s,"if(!reset_n || !run)begin","if(!reset_n || !run || load_mark)begin")
    return change(s,"            for(i=1;i<=7;i=i+1)digit[i]<=0;", """            for(i=1;i<=7;i=i+1)digit[i]<=0;
            if(reset_n && load_mark && mark[13:12]==3)begin
                w<={29'd0,mark[9:7]};mask<={24'd0,mark[6:0],1'b0};
            end""")


def sources(bits,folder,online=True):
    files=doors.sources(bits,folder,online)
    edits={"prefix.sv":lambda s:front(s,bits),"windows.sv":lambda s:tray(s,bits),
           "skip.sv":crate}
    if online:
        edits["top.sv"]=lambda s:change(s,".route(route),",".route(route),.offset(value-entry),.extent(limit-entry),")
    for name,fn in edits.items():
        path=folder/name
        path.write_text(fn(read(path)),encoding="utf8")
    return files


def build(tmp,bits,driver):
    tmp.mkdir(exist_ok=True)
    files=sources(bits,tmp/"source")
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    return old.build(tmp,bits,"first_light",list(map(str,files+[old.PREV/driver])))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a fresh output directory. Set first_light BITS to match.")
    for f in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):
        print(f.name)
