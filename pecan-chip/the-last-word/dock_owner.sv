// Dock between two replaceable readers and the sole lamp path.
// Owner byte 2*g is live. 2*g+1 clamps both sides. FF is a terminal hold.
// Command transport is serialized. Port identity, generation, panel commands,
// fresh request validation and directory approval come from protected logic.
// Save My Seat's seat_rule is reused directly from the adjacent study.
module dock_plan(
    input wire [7:0] fence,
    input wire [63:0] a,b,
    input wire [2:0] cmd,
    input wire port_id,
    input wire [6:0] generation,
    input wire panel_ok,mail_ok,verified,readable,quiescent,
    input wire [1:0] seat,slot,
    input wire lamp,
    input wire [2:0] seat_op,
    input wire [12:0] tag,
    output reg accept,
    output reg [1:0] dest,
    output reg [15:0] payload,
    output wire spend,
    output wire [1:0] enabled
);
    wire current=fence[1]; // generation parity
    wire frozen=fence[0];
    wire match=fence[7:1]==generation;
    wire [63:0] source=current?b:a;
    wire [63:0] target=current?a:b;
    wire [15:0] word_q=source[16*seat+:16];
    wire [15:0] after;
    wire valid,fire;
    wire ctrl=cmd==6 && seat_op>=1 && seat_op<=4 && panel_ok;
    wire admitted=match && !frozen && port_id==current && readable &&
                  ((cmd==0 && mail_ok)||ctrl);
    seat_rule seats(word_q,seat,lamp,ctrl?seat_op:3'd0,slot,admitted,
                    1'b0,tag,valid,after,fire);
    assign enabled=frozen?2'd0:(current?2'd2:2'd1);
    assign spend=accept && cmd==0 && fire;
    function automatic sane(input [15:0] x);
        sane=x[4:0]!=31 && x[9:5]!=31 && (x[11:10]==0?x[9:0]==0:x[15:12]!=0);
    endfunction
    wire image_ok=sane(target[15:0]) && sane(target[31:16]) &&
                  sane(target[47:32]) && sane(target[63:48]);
    always @* begin
        accept=0;dest=2;payload=0;
        if(admitted && valid && after!=word_q)begin
            dest={1'b0,current};payload=after;accept=1;
        end else if(panel_ok && match && fence<254 && quiescent)begin
            payload={8'd0,fence}+16'd1;
            case(cmd)
                1:accept=!frozen; // clamp
                2,4:begin
                    accept=frozen && (cmd==4 || readable);
                    dest={1'b0,!current};payload=cmd==4?0:word_q;
                end
                3:accept=frozen && verified && readable && source==target && image_ok;
                5:accept=frozen && verified && target==0;
                default:accept=0;
            endcase
        end
    end
endmodule

module dock_owner(
    input wire clk,reset_n,inhibit,
    input wire [7:0] fence,input wire [63:0] a,b,
    input wire [2:0] cmd,input wire port_id,input wire [6:0] generation,
    input wire panel_ok,mail_ok,verified,readable,quiescent,
    input wire [1:0] seat,slot,input wire lamp,input wire [2:0] seat_op,
    input wire [12:0] tag,input wire done,
    output wire idle,wr,hold,output wire [1:0] live,
    output reg [1:0] destination,word_index,
    output reg [15:0] wdata,output reg [1:0] light
);
    localparam READY=0,PROGRAM=1,CHECK=2,FIRE=3,DRAIN=4,FAULT=5;
    reg [2:0] state;
    reg [7:0] old_owner;
    reg [1:0] armed;
    wire [1:0] dest,enabled;
    wire accept,spend;
    wire [15:0] payload;
    dock_plan plan(.*);
    assign hold=reset_n && (state==FAULT || fence==255);
    assign idle=reset_n && !hold && state==READY;
    assign wr=reset_n && state==PROGRAM;
    assign live=(idle && !inhibit)?enabled:0;
    wire [63:0] selected=destination[0]?b:a;
    wire [15:0] readback=destination==2?{8'd0,fence}:selected[16*word_index+:16];
    wire gate_power=reset_n && !inhibit;
    always @(posedge clk or negedge gate_power)begin
        if(!gate_power)light<=0;
        else if(state==FIRE && old_owner==fence && !fence[0] && readback==wdata)
            light<=armed;
        else light<=0;
    end
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin
            state<=READY;destination<=0;word_index<=0;wdata<=0;old_owner<=0;armed<=0;
        end else case(state)
            READY:if(accept && (!inhibit || (cmd>=1 && cmd<=5)))begin
                old_owner<=fence;destination<=dest;word_index<=seat;wdata<=payload;
                armed<=spend?(lamp?2'b10:2'b01):2'b00;state<=PROGRAM;
            end
            PROGRAM:if(done)state<=CHECK;
            CHECK:if(readback!=wdata || (destination!=2 && fence!=old_owner))state<=FAULT;
                  else state<=(armed!=0 && !inhibit)?FIRE:READY;
            FIRE:state<=(old_owner==fence && readback==wdata)?DRAIN:FAULT;
            DRAIN:state<=READY;
            default:state<=FAULT;
        endcase
    end
endmodule
