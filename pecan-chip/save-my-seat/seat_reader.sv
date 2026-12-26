// Save My Seat. Credential checks and enrollment live outside these blocks.
// The transport can delay the payload. It has no panel, memory or signer pin.
// Tag [12:11] address, [10:9] module, [8:5] binding, [4] lamp, [3:0] grant.
module request_edge(
    input wire clk,reset_n,open_ok,
    input wire [12:0] challenge,
    input wire sample,level,
    output reg emit_request,output reg [12:0] tag
);
    reg loaded,low_seen,sent;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin loaded<=0;low_seen<=0;sent<=0;emit_request<=0;tag<=0;end
        else begin
            emit_request<=0;
            if(open_ok && (!loaded || challenge!=tag))begin
                tag<=challenge;loaded<=1;low_seen<=sample && !level;sent<=0;
            end else if(loaded && sample && !sent)begin
                if(!level)low_seen<=1;
                else if(low_seen)begin emit_request<=1;sent<=1;end
            end
        end
    end
endmodule

module seat_rule(
    input wire [15:0] word_q,
    input wire [1:0] seat,
    input wire lamp,
    input wire [2:0] operation, // 0 ask, 1 renew, 2 retire, 3 pair, 4 remove
    input wire [1:0] install,
    input wire qualified,paused,
    input wire [12:0] verified_tag,
    output wire valid,
    output reg [15:0] next_word,
    output reg spending
);
    wire [3:0] epoch=word_q[15:12];
    wire [1:0] slot=word_q[11:10];
    wire [4:0] amber=word_q[4:0],blue=word_q[9:5];
    wire [4:0] d=lamp?blue:amber;
    wire [3:0] number=d[4:1]+4'd1; // only meaningful for an open (odd) digit
    assign valid=(amber!=31 && blue!=31 && (slot!=0 ? epoch!=0 : word_q[9:0]==0));
    reg [4:0] new_d;
    always @* begin
        next_word=word_q;spending=0;new_d=d;
        if(valid && qualified && (!paused || operation==2 || operation==4)) begin
            if(operation==4)next_word={epoch,12'd0};
            else if(operation==3 && install!=0)
                next_word=epoch==15 ? 16'hf000 : {epoch+4'd1,install,10'd0};
            else if(slot!=0)begin
                case(operation)
                    0:if(d[0] && verified_tag=={seat,slot,epoch,lamp,number})begin
                          spending=1;new_d=d+5'd1;
                      end
                    1:new_d=d>=29 ? 5'd30 : d+5'd1+d[0];
                    2:new_d=d+d[0];
                    default:new_d=d;
                endcase
                if(lamp) next_word[9:5]=new_d;else next_word[4:0]=new_d;
            end
        end
    end
endmodule

// One reader, four addresses, one in-flight commit. A local panel selects
// its own address and operation. Delivery wires can request a read/compare
// only. The verifier supplies a checked tag; the relay cannot rewrite it.
module seat_reader(
    input wire clk,reset_n,paused,
    input wire panel_ok,input wire [2:0] panel_op,
    input wire [1:0] panel_addr,input wire panel_lamp,input wire [1:0] install,
    input wire mail_ok,input wire [12:0] verified_tag,
    input wire [1:0] destination,input wire requested_lamp,
    input wire [15:0] word_q,input wire done,
    output wire [1:0] addr,output wire wr,output reg [15:0] wdata,
    output wire idle,hold,pause_ack,
    output reg [1:0] start
);
    localparam READY=0,WRITE=1,VERIFY=2,FIRE=3,DRAIN=4,FAULT=5;
    reg [2:0] state;
    reg [1:0] saved_addr,lane;
    wire [1:0] selected=panel_ok?panel_addr:destination;
    wire chosen_lamp=panel_ok?panel_lamp:requested_lamp;
    wire [2:0] op=panel_ok?panel_op:3'd0;
    wire qualified=panel_ok?(panel_op>=1 && panel_op<=4):mail_ok;
    assign addr=state==READY ? selected:saved_addr;
    assign wr=reset_n && state==WRITE;
    assign idle=reset_n && state==READY;
    assign hold=reset_n && state==FAULT;
    assign pause_ack=idle && paused;
    wire valid,spending;
    wire [15:0] next_word;
    seat_rule rule(word_q,selected,chosen_lamp,op,install,qualified,paused,
                   verified_tag,valid,next_word,spending);
    wire enabled=reset_n && !paused;
    always @(posedge clk or negedge enabled)begin
        if(!enabled)start<=0;
        else if(state==FIRE && word_q==wdata)start<=lane;
        else start<=0;
    end
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin state<=READY;lane<=0;saved_addr<=0;wdata<=0;end
        else case(state)
            READY:if(qualified)begin
                if(!valid)state<=FAULT;
                else if(next_word!=word_q)begin
                    saved_addr<=selected;wdata<=next_word;
                    lane<=spending?(chosen_lamp?2'b10:2'b01):2'b00;
                    state<=WRITE;
                end
            end
            WRITE:if(done)state<=VERIFY;
            VERIFY:if(word_q!=wdata)state<=FAULT;
                   else state<=(lane!=0 && !paused)?FIRE:READY;
            FIRE:state<=word_q==wdata?DRAIN:FAULT;
            DRAIN:state<=READY;
            default:state<=FAULT;
        endcase
    end
endmodule

// The protected side has one private storage interface, with no bus-write pin.
module single_owner(
    input wire clk,reset_n,paused,
    input wire panel_ok,input wire [2:0] panel_op,
    input wire [1:0] panel_addr,input wire panel_lamp,input wire [1:0] install,
    input wire mail_ok,input wire [12:0] verified_tag,
    input wire [1:0] destination,input wire requested_lamp,
    output wire idle,hold,pause_ack,output wire [1:0] start
);
    wire done,wr;
    wire [1:0] addr;
    wire [15:0] word_q,wdata;
    seat_reader gate(.*);
    seat_storage storage(clk,addr,wr,wdata,done,word_q);
endmodule

// Asynchronous stable reads. done promises durability before readback.
// The behavioral model keeps words through reset. Substitute a qualified
// memory and supervisor before physical use. This is a black box for synthesis.
`ifndef BENCH_NVM
(* blackbox *)
`endif
module seat_storage(input wire clk,input wire [1:0] addr,input wire wr,
    input wire [15:0] wdata,output wire done,output wire [15:0] word_q);
`ifdef BENCH_NVM
    reg [15:0] words[0:3];
    integer i;
    initial for(i=0;i<4;i=i+1)words[i]=0;
    assign word_q=words[addr];
    assign done=wr;
    always @(posedge clk)if(wr)words[addr]<=wdata;
`endif
endmodule
