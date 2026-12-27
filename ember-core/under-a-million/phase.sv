`include "format.svh"
// Public arithmetic for one admissible phase. No record ID enters a lane.
// These signals are internal. A reserved position on 33 bits keeps its
// original extent even when its underlying profile would fail validation.
module phase_leaf #(parameter integer BITS=32)(
    input wire [3:0] tag,input wire [6:0] mask,
    input wire [2:0] first_k,last_k,
    input wire [7:0] trays,width,input wire [8:0] period_value,phase_number,
    output reg keep,output wake_block_t leaf
);
    integer i,k,n,t,g,w,y,top,bottom,raw[1:7],count,slots,offset,j,turn;
    reg possible,low_hit,high_hit;
    always @* begin
        w={24'b0,width}; y={23'b0,phase_number};
        k=last_k==0?1:{29'b0,last_k};
        t={24'b0,trays};
        g=tag==9?150*y+40*((y+k-1)/k):0;
        top=0;bottom=256;possible=1;count=0;slots=0;low_hit=0;high_hit=0;
        n=0;offset=0;turn=0;
        for(i=1;i<=7;i=i+1)begin
            raw[i]=0;
            if(mask[i-1])begin
                count=count+1;
                if(tag==11)begin
                    offset=(i-y%i)%i;
                    if(offset==0)low_hit=1;
                    if((y+w)%i==0)high_hit=1;
                    if(offset<=w)slots=slots+1+(w-offset)/i;
                end else begin
                    if(tag==9)begin
                        turn=(g+150*i+39)/(150*i+40);
                        n=(g-40*turn)/150;
                        if(n<0 || 150*n+40*((n+i-1)/i)!=g)possible=0;
                    end else n=t*i-y%i;
                    if(n>255 || n<0)possible=0;
                    raw[i]=n;
                    if(n<bottom)bottom=n;
                    if(n>top)top=n;
                end
            end
        end
        leaf='0;keep=0;
        if(tag==11)begin
            keep=low_hit && high_hit && !(BITS==32 && first_k==1 && w>6 &&
                 {23'b0,period_value}%7==0 && period_value!=420 && y!=0 && (w+y)%7!=0);
            leaf.kind=5;leaf.possible=1;leaf.p=first_k;leaf.width=width;
            leaf.x=period_value;leaf.y=phase_number;
            leaf.slots=slots[10:0];leaf.span=9'(256-w);
        end else if(tag==9 || tag==10)begin
            if(bottom>=top)possible=0;
            keep=(BITS==33)||possible;
            leaf.kind=tag==9?3:4;leaf.possible=possible;leaf.width=8'(top-bottom);
            leaf.slots=count[10:0];leaf.span=BITS==33?9'd256:9'(256-top+bottom);
            for(j=1;j<=7;j=j+1)
                leaf.rows[16*(j-1)+:16]=mask[j-1]?{2{8'(raw[j]-bottom)}}:16'h00ff;
        end
    end
endmodule

// Private arithmetic decoder for a captured span. Each tick consumes one
// phase. An invalid compact phase has zero length. A broad hole consumes
// its original length but cannot become a working record.
module phase_expand #(parameter integer BITS=32)(
    input wake_block_t packet,input wire [8:0] index,
    output wake_block_t result,output wire valid,output wire [32:0] size
);
    wire selected;
    wire [9:0] offset={1'b0,packet.y}+{1'b0,index};
    phase_leaf #(.BITS(BITS)) decode(.tag(packet.kind),.mask(packet.rows[39:33]),
        .first_k(packet.p),.last_k(packet.q),.trays(packet.trays),.width(packet.width),
        .period_value(packet.x),.phase_number(offset[8:0]),.keep(selected),.leaf(result));
    assign valid=index<packet.span && selected && !offset[9];
    assign size=valid ? 33'(result.span)*33'(result.slots):33'd0;
endmodule
