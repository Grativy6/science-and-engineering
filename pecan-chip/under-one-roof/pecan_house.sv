// The private memory boundary is internal. Only the independent trusted
// verifier and the human panel may drive these ports. No raw host mux.
module pecan_house #(parameter ATOMIC=1)(
    input wire clk,reset_n,paused,
    input wire [9:0] offers,
    input wire [1:0] op,
    input wire [3:0] target,
    output wire [1:0] lamps,
    output wire idle,hold,pause_ack
);
    wire [15:0] a,b,word_q,wdata,current;
    wire [7:0] selector;
    wire [9:0] start;
    wire [2:0] addr;
    wire wr,done;
    house_owner #(.ATOMIC(ATOMIC)) controller(.*);
    house_nvm #(.ATOMIC(ATOMIC)) memory(clk,wr,addr,wdata,a,b,word_q,selector,done);
endmodule

// A physical implementation needs an independently qualified storage macro.
// The fixture below preserves storage through logic resets and never rolls
// back on its own. Torn writes are exercised by cuts_tb.sv separately.
`ifndef BENCH_NVM
(* blackbox *)
`endif
module house_nvm #(parameter ATOMIC=1)(
    input wire clk,wr,input wire [2:0] addr,input wire [15:0] wdata,
    output wire [15:0] a,b,word_q,output wire [7:0] selector,output wire done
);
`ifdef BENCH_NVM
    reg [15:0] aa=0,bb=65535,w=0;
    reg [7:0] ss=255;
    assign a=aa;assign b=bb;assign word_q=w;assign selector=ss;assign done=wr;
    always @(posedge clk) if(wr)begin
        if(ATOMIC)begin
            if(addr!=5)$fatal(1,"word address");w<=wdata;
        end else case(addr)
          0:aa[7:0]<=wdata[7:0];1:aa[15:8]<=wdata[7:0];
          2:bb[7:0]<=wdata[7:0];3:bb[15:8]<=wdata[7:0];
          4:ss<=wdata[7:0];default:$fatal(1,"byte address");
        endcase
    end
`endif
endmodule
