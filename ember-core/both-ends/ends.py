"""One combinational lane with directional packet replay and staggered banks."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
QUARTER=HERE.parent/"quarter-turn"
SHORT=HERE.parent/"short-circuit"
sys.path[:0]=[str(SHORT),str(QUARTER)]
import ranked,scaled,quarter
from quarter import change,read,need,old
LIMIT={32:1679,33:1649}
# Each event is precisely one bank update. The optional seven-slot
# control leaves the last falling edge idle but still samples a veto.
PINS=["clk","eighth","quad","third"]
def clock_bank(rate):
    clks=PINS if rate>=7 else ["clk","quad"]
    cols="abcdefgh"[:rate]
    lines=["module edge_bank #(parameter integer N=1)(",
           "    input wire "+",".join(clks)+",reset_n,primed,",
           "    input wire [N-1:0] next_value,output wire [N-1:0] value);",
           "    reg [N-1:0] "+",".join(cols)+";"]
    for i,b in enumerate(cols):
        sign="posedge" if i<len(clks) else "negedge"
        guard="if(primed)" if i else ""
        other=" ^ ".join(x for x in cols if x!=b)
        lines.extend([f"    always @({sign} {clks[i%len(clks)]} or negedge reset_n)",
                      f"        if(!reset_n){b}<='0;else {guard} {b}<=next_value ^ {other};"])
    lines+=["    assign value="+" ^ ".join(cols)+";","endmodule",""]
    return "\n".join(lines)

def phases(name,s,rate):
    if rate<7:return s
    if name=="prefix.sv":s=change(s,quarter.banks.FOUR,"")
    s=s.replace("clk,quad,reset_n","clk,eighth,quad,third,reset_n")
    s=s.replace(".clk(clk),.quad(quad),",".clk(clk),.eighth(eighth),.quad(quad),.third(third),")
    if name=="top.sv":
        poison=[]
        for pin in ("eighth","third"):
            for sign in ("pos","neg"):
                bit=pin+"_"+sign
                poison.append(bit)
                s=change(s,"    reg late,q_rise,q_fall;",f"""    reg {bit};
    always @({sign}edge {pin} or negedge reset_n)
        if(!reset_n){bit}<=0;
        else if(started && !accepted && !refused && changed){bit}<=1;
    reg late,q_rise,q_fall;""")
        s=change(s,"!late && !q_rise","!late && "+" && ".join("!"+v for v in poison)+" && !q_rise")
    return s+("\n"+clock_bank(rate) if name=="prefix.sv" else "")

def divide(s):
    # 3 most significant dividend bits on the first visit, then 15 pairs.
    s=change(s,"wire [10:0] shifted=leading ? {1'b0,rem,quot[32]} : {rem,quot[32:31]};",
             "wire [10:0] shifted={rem,quot[32:31]};")
    s=change(s,"wire [10:0] d3=d1+d2;","""wire [10:0] d3=d1+d2;
    wire [2:0] head=quot[32:30];
    wire [2:0] head_digit=winner.span>7 ? 3'd0 :
                        head / (winner.span[2:0]==0 ? 3'd1 : winner.span[2:0]);
    wire [2:0] head_rem=head-head_digit*winner.span[2:0];""")
    s=change(s,"nx_count=count+(count>0 && count<33 ? 6'd2 : 6'd1);",
             "nx_count=leading ? 6'd3 : count+(count<33 ? 6'd2 : 6'd1);")
    s=change(s,"{quot[31:0],digit[0]}","{quot[29:0],head_digit}")
    s=change(s,"nx_rem=reduced[8:0];","nx_rem=leading ? {6'b0,head_rem} : reduced[8:0];")
    return s.replace("Leading bit first","Leading three bits first")

def shorten(s,bits):
    align=10 if bits==32 else 15
    s=change(s,"    wire spare=winner.kind==12;","""    wire spare=winner.kind==12;
    wire reverse_side;
    // Only the selected packet is recovered. A partial final row must
    // start at its last real phase, not at the rectangular padding.
    wire [32:0] forward_offset=original-cursor;
    wire [32:0] reverse_offset=limit-1'b1-original;
    wire reverse_match=(item.kind==14 || item.kind==ALIGN_TAG ||
        (item.kind==12 && item.rows[61:53]>60)) && forward_offset>reverse_offset;
    wire next_reverse=match_here ? reverse_match : reverse_side;
    edge_bank #(.N(1)) side_bank(clk,quad,reset_n,primed,next_reverse,reverse_side);
    wire [8:0] height=winner.rows[61:53];
    wire [8:0] available=winner.y-{1'b0,first_w}+9'd1;
    wire [8:0] actual=height<available?height:available;
    wire [7:0] endpoint_w=reverse_side?last_w:first_w;
    wire [12:0] row_index=reverse_side ? {4'd0,actual}-13'd1-within_row : within_row;
    wire [12:0] packet_length;
    folded_count lengths(.packet(winner),.length(packet_length));
    // The ternary ordering is unchanged after deleting forced-zero digits.
    wire [5:0] active_digits=winner.rows[45:40];
    integer j3;
    reg [12:0] combinations,unpacked,rest3;
    always @* begin
        combinations=1;
        for(j3=0;j3<6;j3=j3+1)
            if(active_digits[j3])combinations=combinations*13'd3;
        rest3=reverse_side?combinations-1'b1-phase_index:phase_index;
        unpacked=0;
        for(j3=5;j3>=0;j3=j3-1)if(active_digits[j3])begin
            unpacked=unpacked+(rest3%13'd3)*13'(3**(5-j3));
            rest3=rest3/13'd3;
        end
    end
    wire [12:0] replay_index=spare?row_index:winner.kind==14?
            (phase_index<combinations?unpacked:13'd729):
            reverse_side?packet_length-1'b1-phase_index:phase_index;""".replace("ALIGN_TAG",str(align)))
    s=change(s,"wire [7:0] middle=winner.rows[61:53]>60 ? first_w : width_sum[8:1];",
             "wire [7:0] middle=winner.rows[61:53]>60 || last_w-first_w<8 ? first_w : width_sum[8:1];")
    s=change(s,"window.width=first_w;","window.width=endpoint_w;")
    s=change(s,"window.trays=middle;","window.trays=reverse_side?last_w:middle;")
    s=change(s,"nx_g={1'b0,item.width};","nx_g=reverse_match?{1'b0,item.trays}:{1'b0,item.width};")
    s=change(s,"else if(choose_left)begin nx_last_w=middle;", """else if(reverse_side)begin
                if(choose_left)nx_first_w=last_w;
                else begin nx_last_w=last_w-1'b1;nx_g={1'b0,last_w}-1'b1;end
            end else if(choose_left)begin nx_last_w=middle;""")
    s=change(s,".index(spare?within_row:phase_index)",".index(replay_index)")
    s=change(s,"nx_found=1;nx_winner=item;nx_quot=original-cursor;",
             "nx_found=1;nx_winner=item;nx_quot=reverse_match?reverse_offset:forward_offset;")
    return change(s,"nx_winner=leaf;","nx_winner=leaf;if(reverse_side)nx_quot=phase_size-1'b1-quot;")

def schedule(bits,rate,variant="fast",cut=0):
    peak=(quarter.PEAK if variant=="original" else LIMIT)[bits]-cut
    steps=peak+(30 if bits==32 else 33)-int(variant=="fast")
    turns=(steps+rate-1)//rate
    return dict(work=steps,capture=turns+1,ready=turns+2,reply=turns+11)

def sources(bits,folder,rate=8,variant="fast",cut=0):
    need(rate in (2,4,7,8) and bits in (32,33) and variant in ("fast","original","walk"),"configuration")
    delta=0 if variant=="original" else quarter.PEAK[bits]-LIMIT[bits]
    files=quarter.sources(bits,folder,min(rate,4),True,delta+cut)
    for f in files:
        if f.suffix!=".sv":continue
        s=(ranked if bits==32 else scaled).transform(f.name,read(f))
        if variant!="original":
            if f.name=="prefix.sv":
                s=change(s,"wire striped=seek && window.rows[61:53]>60;",
                         "wire striped=seek && window.width==window.trays;")
            if f.name=="resolve.sv":
                s=shorten(s,bits)
                if rate==2:s=change(s,"side_bank(clk,quad,","side_bank(clk,")
                if variant=="fast":s=divide(s)
        f.write_text(phases(f.name,s,rate),encoding="utf8")
    return files

if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("Use format (32/33), work slots (2/4/7/8), fresh output directory")
    for p in sources(int(sys.argv[1]),Path(sys.argv[3]),int(sys.argv[2])):print(p.name)
