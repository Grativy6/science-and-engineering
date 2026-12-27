"""Compose four mutually exclusive paths from The Fork in a fresh folder."""
from pathlib import Path
import re,sys,tempfile,json
from address import layout
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"the-fork"
sys.path.insert(0,str(BASE))
import lane
from lane import old,read,need,change,both

REPLAY=2304
EDGES={32:13235,33:12495}


def front(s,bits):
    s=s[:s.index("module walk #")]
    s=change(s,"    input wire clk,reset_n,run,","""    input wire clk,reset_n,run,late_spare,seek,
    input wake_block_t window,
    output wire seek_last,output wire [32:0] seek_value,""")
    # Spare packets can still be up to 7424 slots before bisection.
    s=change(s,"7424>>height_bits","2304>>height_bits") if bits==32 else change(s,"7424/(L>0?L:1)","2304/(L>0?L:1)")
    s=change(s,"period>max_per && m==6;","period>max_per && (late_spare ? m==6 : m==1);")
    s=change(s,"state<=SIMPLE;simple_kind<=0;w<=1;mask<=2;t<=1;ph<=0;m<=1;period<=2;",
        """state<=late_spare?PERIOD:SIMPLE;simple_kind<=0;w<=1;mask<=2;t<=1;ph<=0;
            m<=late_spare?2:1;period<=late_spare?4:2;""")
    # Share every diagonal calculation and the four accumulator registers.
    # Seek input is a private replay subinterval. It does not overlap run.
    a=s.index("        add_f=ph-w;")
    b=s.index("    end\n\n",a)
    part=s[a:b]
    names={"w":"start_w","ph":"endpoint","period":"period_in","allowed":"capacities",
           "trim":"special","band_end":"end_w"}
    part=re.sub(r"\b(w|ph|period|allowed|trim|band_end)\b",lambda m:names[m.group()],part)
    part="""        start_w=seek?{24'd0,window.width}:w;
        end_w=seek?{24'd0,window.trays}:band_end;
        endpoint=seek?{23'd0,window.rows[70:62]}:ph;
        period_in=seek?{23'd0,window.x}:period;
        capacities=seek?{24'd0,window.rows[39:33],1'b0}:allowed;
        special=seek?(BITS==32 && window.p==1 && period_in%7==0 && period_in!=420):trim;
"""+part
    s=s[:a]+part+s[b:]
    s=change(s,"    reg trim;","""    reg trim,special;
    integer start_w,end_w,endpoint,period_in,capacities;
    assign seek_last=endpoint>=smaller({23'd0,window.y},period_in-1+end_w);
    assign seek_value={1'b0,32'(subtotal+weight)};""")
    s=change(s,"        if(!reset_n || !run)begin","""        if(reset_n && seek)begin
            if(seek_last)begin
                cnt<=0;sum_f<=0;sum_c<=0;sum_fc<=0;subtotal<=0;
            end else begin
                cnt<=ncnt;sum_f<=nf;sum_c<=nc;sum_fc<=nfc;
                subtotal<=subtotal+weight;
            end
        end else if(!reset_n || !run)begin""")
    # The timer itself fits in 14 bits.
    s=change(s,"reg [14:0] left;","reg [13:0] left;")
    s=change(s,"left<=15'(EDGES)","left<=14'(EDGES)")
    return s+read(HERE/"walk.sv")+"\n"


def tail(s):
    s=change(s,"input wire clk,reset_n,run,","input wire clk,reset_n,run,late_crate,")
    s=change(s,"state<=SETUP;w<=1;mask<=2;","state<=SETUP;w<=late_crate?((BITS==32)?3:4):1;mask<=2;")
    return change(s,"if(w==6)state<=DONE;","if(w==(late_crate?6:((BITS==32)?2:3)))state<=DONE;")


def unpack(s):
    # For each axis the lower offset is either zero alone, or positive.
    # There are at most 6 choices. Rebase each 6-by-6 grid at its minima.
    s=change(s,"left_rank={26'd0,index[11:6]};","left_rank={19'd0,index}/36;")
    s=change(s,"ax={29'd0,index[5:3]};ay={29'd0,index[2:0]};","""ax={23'd0,packet.x}+({19'd0,index}%36)/6;
        ay=bb0+{19'd0,index}%6;""")
    return change(s,"8x8","6x6")


def resolve(s):
    s=change(s,"    input wire upper,drained,input wire [32:0] cut,","""    input wire drained,input wire [32:0] route_start,route_limit,
    output wire seek,output wake_block_t window,
    input wire seek_last,input wire [32:0] seek_value,""")
    s=change(s,"cursor<=upper?cut:33'd1;","cursor<=route_start;")
    s=change(s,"expected_end<=upper?(BITS==32?33'd4201456088:33'd7433170328):cut;","expected_end<=route_limit;")
    s=change(s,"    wake_block_t leaf;",read(HERE/"seek.inc")+"\n    wake_block_t leaf;")
    s=change(s,".packet(winner),.index(phase_index)",".packet(replay_item),.index(spare?within_row:phase_index)")
    s=change(s,"wire hit_phase=winner.kind>=9","wire hit_phase=!seek && winner.kind>=9")
    s=change(s,"// The same 7424 edges","// The same 2304 edges")
    s=change(s,"if(winner.kind>=9 && take_phase)begin","""if(seek)begin
                      if(seek_last && !choose_left)quot<=quot-seek_value;
                  end else if(winner.kind>=9 && take_phase)begin""")
    s=change(s,"phase_index==7423","phase_index==2303")
    return s.replace("// The key cannot affect traversal.","// The word selects a private path at launch.")


def top(s,bits):
    a,b,c=layout()[bits-32]
    s=change(s,f"localparam [32:0] CUT=33'd{b};",f"""localparam [32:0] A=33'd{a},B=33'd{b},C=33'd{c};
    localparam [32:0] END_ADDR=33'd{4201456088 if bits==32 else 7433170328};
    wire seek,seek_last;
    wire [32:0] seek_value;
    wake_block_t window;""")
    s=change(s,"    wire choose_upper=33'(key)>=CUT;","""    wire [32:0] value=33'(key);
    wire [1:0] route=value<B?(value<A?2'd0:2'd1):(value<C?2'd2:2'd3);
    wire [32:0] entry=value<B?(value<A?33'd1:A):(value<C?B:C);
    wire [32:0] limit=value<B?(value<A?A:B):(value<C?C:END_ADDR);""")
    wires=".seek(seek),.window(window),.seek_last(seek_last),.seek_value(seek_value),"
    s=change(s,".upper(choose_upper),.drained",".route(route),"+wires+".drained")
    return change(s,".upper(choose_upper),.cut(CUT),",".route_start(entry),.route_limit(limit),"+wires)


def sources(bits,folder,online=True):
    files=lane.sources(bits,folder,online)
    edits={"prefix.sv":lambda s:front(s,bits),"skip.sv":tail,"phase.sv":unpack,
           "windows.sv":lambda s:change(s,"13'(64<<w)","13'(36<<w)")}
    if online:edits.update({"resolve.sv":resolve,"top.sv":lambda s:top(s,bits)})
    for name,proc in edits.items():
        p=folder/name
        p.write_text(proc(read(p)),encoding="utf8")
    return files


def build(tmp,bits,driver):
    tmp.mkdir(exist_ok=True)
    files=sources(bits,tmp/"source")
    if driver!="interruption.cpp":
        files.extend(old.PREV/p for p in old.EARLIER)
    files.append(old.PREV/driver)
    return old.build(tmp,bits,"first_light",list(map(str,files)))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a new folder. Use the same width for first_light.")
    for f in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):
        print(f.name)
