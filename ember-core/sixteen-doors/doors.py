"""Assemble the single-lane readers into a fresh directory. No recorded inputs."""
from pathlib import Path
import json,sys,tempfile
from limits import layout,MARKS
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"the-eighth-turn"
sys.path.insert(0,str(BASE))
import eight
from eight import lane,old,read,change,need,both

REPLAY={32:729,33:786}
EDGES={32:3297,33:3111}


def clip(s,a,b,replacement):
    first=s.index(a)
    return s[:first]+replacement+s[s.index(b,first+len(a)):]


def front(s):
    s=s[:s.index("// This walker,")]
    s=change(s,"input wire [1:0] spare_part","input wire [3:0] part")
    s=change(s,"reg [12:0] left;","reg [11:0] left;")
    s=change(s,"left<=13'(EDGES)","left<=12'(EDGES)")
    s=change(s,"1368","729")
    s=clip(s,"        // Keep tall","        if(trim && w<=6)", """        if(limit>60)band_end=smaller(band_end,w+(729-limit)/12);
""")
    s=change(s,"    assign seek_last=endpoint>=",read(HERE/"stripe.inc")+"""
    wire striped=seek && window.rows[61:53]>60;
    assign seek_last=striped ? endpoint==start_w+11 : endpoint>=""")
    s=change(s,"        weight=0;\n        if(special", """        weight=0;
        if(striped)weight=stripe(endpoint-start_w,start_w,
            smaller(period_in,{23'd0,window.y}-start_w+1),capacities,{31'd0,special});
        else if(special""")
    # All three simple rules have the same 255 widths and a quadratic
    # slot count. A packet stores their closed extent, followed by unrank.
    s=clip(s,"            emit=run;item.kind=simple_kind","        end else begin\n            item.p=p", """            emit=run;item.kind=9;item.p=0;item.q=simple_kind[2:0];
            item.span=255;item.rows[32:0]=7*(255*256 + 255*255*256/2 - 255*256*511/6);
""")
    s=clip(s,"    // Skip the loop","    always @(posedge clk)","""    // One final sentinel transfers control without counting a new group.
    assign final_tick=run && ((BITS==32 && part==0 && state==MASK && mask==200) ||
        (state==PERIOD && (
            (m==6 && period>max_per) ||
            (BITS==32 ?
             ((part==1 && m==1 && period==4) ||
              (part==2 && m==1 && period==42) ||
              (part==3 && m==2 && period==4) ||
              (part==4 && m==2 && period==140) ||
              (part==5 && m==3 && period==84) ||
              (part==6 && m==4 && period==140)) :
             ((part==0 && m==1 && period==14) ||
              (part==1 && m==1 && period==105) ||
              (part==2 && m==2 && period==28) ||
              (part==3 && m==3 && period==6) ||
              (part==4 && m==3 && period==105) ||
              (part==5 && m==4 && period==420))))));
""")
    s=clip(s,"            state<=spare_part","        end else case(state)", """            state<=part==0 ? SIMPLE : BITS==32 && part==1 ? MASK : PERIOD;
            simple_kind<=0;w<=1;mask<=part==1?200:2;t<=1;ph<=0;
            if(BITS==32)begin
                m<=part<=3?1:part<=5?2:part==6?3:4;
                period<=part<=1?2:part==3?42:part==6?84:part>=5?140:4;
            end else begin
                m<=part<=2?1:part==3?2:part<=5?3:4;
                period<=part==0?2:part==1?14:part==2?105:part==3?28:part==4?6:part==5?105:420;
            end
""")
    s=clip(s,"          SIMPLE:begin","          MASK:begin","""          SIMPLE:begin
              if(simple_kind==2)state<=MASK;
              else simple_kind<=simple_kind+1;
          end
""")
    s=change(s,"              end else if(cycle_length(allowed)!=period)", """              end else if(period<max_per && 2*period>max_per)period<=max_per;
              else if(cycle_length(allowed)!=period)""")
    return s+read(HERE/"walk.sv")+"\n"

def tray(s):
    s=change(s,"run,last_trays,","run, input wire [3:0] part,")
    s=change(s,"localparam SLIM=BITS==32;", """function automatic integer shape_budget(input integer width);
        integer b,count,groups;
        begin
            count=1+6+(SLIM?1:6)*(width-1);
            for(b=2;b<=6;b=b+1)if(b<=width)begin
                groups=(b==2 && width>=4)?width-1+(1<<(width-4)):(1<<(width-b));
                count=count+(7-b)*groups;
            end
            shape_budget=count*6;
        end
    endfunction
    localparam SLIM=BITS==32;""")
    s=change(s,"13'(36*(w+(1<<(w-1))))","13'(shape_budget(w))")
    s=change(s,"p<=last_trays?(BITS==32?5:6):1;q<=last_trays?7:2;r<=0;w<=1;", """if(SLIM)begin
                p<=part==8?1:part==9?4:5;q<=part==8?2:part==9?5:7;
            end else begin
                p<=part==7?1:part==8?4:6;q<=part==7?2:part==8?6:7;
            end
            r<=0;w<=1;""")
    return clip(s,"else if(last_trays ?","state<=DONE;", """                else if((p==6 && q==7) || (SLIM?
                    ((part==8 && p==3 && q==7)||(part==9 && p==5 && q==6)):
                    ((part==7 && p==4 && q==5)||(part==8 && p==5 && q==7))))
                    """)


def recover(s):
    s=clip(s,"    // Unrank a preorder","    integer left_rank","    // Compressed preorder of the slope subsets.\n")
    s=clip(s,"    always @* begin\n        shape='0;","        depth=0;previous=0;",read(HERE/"narrow.inc")+"\n        shape='0;legal_shape=chosen_shape;\n")
    s=clip(s,"        ax={23'd0,packet.x}+({19'd0,index}%36)/6;","    end\n\n    wire ","")
    return change(s,"if(packet.kind==13)begin", """if(packet.kind==9 && packet.p==0)begin
            result='0;result.kind={1'b0,packet.q};result.p=1;result.q=7;
            result.width=index[7:0]+1'b1;result.span=9'd255-index[8:0];
            result.slots=11'(7*(delta+2));result.possible=1;
            valid=index<length;
        end else if(packet.kind==13)begin""")


def crate(s,bits):
    s=change(s,"input wire [1:0] crate_part","input wire [3:0] part")
    # Only five or seven constant restart pairs. The general tray tail on
    # path 9 continues into the first crate segment.
    pieces=[(i,*divmod(m-500000,1000)) for i,m in enumerate(MARKS[bits]) if m>=500000]
    if bits==33:pieces.insert(0,(9,1,1))
    def select(field,scale):
        return "".join(f"part=={row[0]}?{scale*row[field]}:" for row in pieces[1:])+str(pieces[0][field]*scale)
    end=" ||\n                 ".join(f"(part=={a[0]} && w=={b[1]} && mask=={2*b[2]})"
                                    for a,b in zip(pieces,pieces[1:]))
    s=clip(s,"w<=crate_part==3?",";f<=0;t<=1;",f"w<={select(1,1)};\n            mask<={select(2,2)}")
    s=clip(s,"              if(crate_part==2 &&","                  state<=DONE;",f"              if({end})\n")
    return change(s,"if(w==(crate_part>=2?6:((BITS==32)?2:3)))","if(w==6)")


def top(s,bits):
    cuts=layout()[bits-32]
    names="ABCDEFGHIJKLMNO"
    s=clip(s,"    localparam [32:0] A=","    localparam [32:0] END_ADDR=",
           "    localparam [32:0] "+",\n        ".join(f"{n}=33'd{v}" for n,v in zip(names,cuts,strict=True))+";\n")
    def tree(values,lo=0,hi=16):
        if hi==lo+1:return values[lo]
        mid=(lo+hi)//2
        return f"(value<{names[mid-1]}?{tree(values,lo,mid)}:{tree(values,mid,hi)})"
    logic="    wire [3:0] route="+tree(["4'd"+str(i) for i in range(16)])+";\n"
    logic+="    wire [32:0] entry="+tree(["33'd1",*names])+";\n"
    logic+="    wire [32:0] limit="+tree([*names,"END_ADDR"])+";\n"
    return clip(s,"    wire [2:0] route=","    // Keep fine-grained",logic)


def resolve(s,bits):
    s=change(s,"wire [7:0] middle=width_sum[8:1];","""// Tall groups advance by one whole width, in twelve residue sums.
    // Short groups keep their original diagonal bisection.
    wire [7:0] middle=winner.rows[61:53]>60 ? first_w : width_sum[8:1];""")
    return change(s,"phase_index==1367",f"phase_index=={REPLAY[bits]-1}").replace("same 1368",f"same {REPLAY[bits]}")


def sources(bits,folder,online=True):
    files=eight.sources(bits,folder,online)
    edits={"prefix.sv":front,"windows.sv":tray,"phase.sv":recover,"skip.sv":lambda s:crate(s,bits)}
    if online:edits.update({"top.sv":lambda s:top(s,bits),"resolve.sv":lambda s:resolve(s,bits)})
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
