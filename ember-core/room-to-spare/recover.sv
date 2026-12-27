`include "format.svh"
// One original leaf per private edge. Holes still consume their old extent.
// Span is used by ordinary groups. Spare rectangles store their padded
// size explicitly and a general crate packet uses 3^6 possible indices.
module folded_count(input wake_block_t packet,output wire [12:0] length);
    assign length=packet.kind==12 ? packet.rows[52:40] :
                  packet.kind==14 ? 13'd729 : {4'd0,packet.span};
endmodule

module recover #(parameter integer BITS=32)(
    input wake_block_t packet,input wire [12:0] index,
    output reg valid,output wake_block_t result,output wire [32:0] size
);
    wire [12:0] length;
    folded_count count(.packet(packet),.length(length));
    wire band=packet.kind==12;
    wire [12:0] f=index & ((13'd1<<packet.last)-1'b1);
    wire [12:0] w={5'b0,packet.width}+(index>>packet.last);
    wire [9:0] original={1'b0,packet.y}+{1'b0,index[8:0]};
    wire selected;
    wake_block_t phase_item;
    phase_leaf #(.BITS(BITS)) single(
        .tag(band?4'd11:packet.kind),.mask(packet.rows[39:33]),
        .first_k(packet.p),.last_k(packet.q),.trays(packet.trays),
        .width(band?w[7:0]:packet.width),.period_value(packet.x),
        .phase_number(band?f[8:0]:original[8:0]),
        .keep(selected),.leaf(phase_item));

    integer j,delta,low,block_width,p,q,code,choice,high,owners;
    reg hit_zero,hit_high,proper;
    wire [6:0] mask=packet.rows[39:33], triple=packet.rows[46:40];
    always @* begin
        result=phase_item;
        valid=selected && index<length && (band ?
            (f<{4'd0,packet.x} && f+w<={4'd0,packet.y} && w<={5'd0,packet.trays}) :
            !original[9]);
        delta={19'd0,index};p={29'd0,packet.p};q={29'd0,packet.q};
        low=0;high=0;block_width=0;owners=0;code=delta;choice=0;
        hit_zero=0;hit_high=0;proper=1;
        if(packet.kind==13)begin
            result=packet;result.kind=6;
            result.trays=packet.trays+index[7:0];
            block_width={24'd0,packet.width}+(q-p)*delta;
            result.width=block_width[7:0];result.span=9'(256-block_width);
            for(j=0;j<7;j=j+1)begin
                low={24'd0,packet.rows[33+11*j+:8]}+(j+1-p)*delta;
                high=low+{29'd0,packet.rows[41+11*j+:3]};
                result.rows[16*j+:16]=(p<=j+1 && j+1<=q)?{high[7:0],low[7:0]}:16'h00ff;
            end
            valid=index<length;
        end else if(packet.kind==14)begin
            // The highest active capacity changes first. Capacity seven
            // always has one digit since the spread is bounded by six.
            result='0;result.kind=8;result.possible=1;result.width=packet.width;
            result.span=9'd256-{1'b0,packet.width};
            for(j=6;j>=0;j=j-1)begin
                choice=(j==6)?0:code%3;
                if(j!=6)code=code/3;
                if(!triple[j] && choice!=0)proper=0;
                result.rows[16*j+:16]=16'h00ff;
                if(mask[j])begin
                    low={29'd0,packet.rows[47+3*j+:3]}+(choice==2?j+1:0);
                    high=low+(choice==1?j+1:0);
                    owners=owners+(choice==1?2:1);
                    if(low==0)hit_zero=1;
                    if(high=={24'd0,packet.width})hit_high=1;
                    result.rows[16*j+:16]={high[7:0],low[7:0]};
                end
            end
            result.slots=owners[10:0];
            valid=index<length && proper && hit_zero && hit_high;
        end
    end
    assign size=valid ? 33'(result.span)*33'(result.slots):33'd0;
endmodule
