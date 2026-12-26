// Private storage port behind a single lamp arbiter. The external verifier
// owns the slot mapping and all OK strobes. No external journal-write pin.
module pecan_owner #(parameter ATOMIC=0)(
    input wire clk,reset_n,stop,
    input wire update_ok, input wire [3:0] proposal,
    input wire panel_ok, input wire [3:0] panel_target,
    input wire left_ok, input wire [3:0] left_record,
    input wire right_ok, input wire [3:0] right_record,
    output wire idle,stop_ack,hold, output wire [4:0] selected_code,
    output wire [1:0] start
);
    wire [7:0] bank_a, bank_b, selector;
    wire [15:0] word_q,wdata;
    wire [1:0] addr;
    wire wr,done;
    one_journal #(.ATOMIC(ATOMIC),.LOCAL_SLOTS(1)) logic_core (.*);
    private_nvm #(.ATOMIC(ATOMIC)) store(clk,wr,addr,wdata,bank_a,bank_b,selector,word_q,done);
endmodule

// Replace the black box with the characterized macro and its write barrier.
// reset_n must remain low until all writes settle and read outputs are valid.
`ifndef BENCH_NVM
(* blackbox *)
`endif
module private_nvm #(parameter ATOMIC=0)(
    input wire clk,wr, input wire [1:0] addr,input wire [15:0] wdata,
    output wire [7:0] bank_a,bank_b,selector,output wire [15:0] word_q,output wire done
);
`ifdef BENCH_NVM
    // Factory image exactly once, before the first power cycle. This
    // behavioral fixture takes one clock per durable write. It is not a
    // synthesized persistence claim. journal_tb injects faults separately.
    reg [7:0] a=0,b=255,s=255;
    reg [15:0] w=0;
    assign bank_a=a;assign bank_b=b;assign selector=s;assign word_q=w;
    assign done=wr;
    always @(posedge clk) if(wr)begin
        if(ATOMIC)begin
            if(addr!=3)$fatal(1,"word port");w<=wdata;
        end else case(addr)
            0:a<=wdata[7:0];1:b<=wdata[7:0];2:s<=wdata[7:0];
            default:$fatal(1,"byte port");
        endcase
    end
`endif
endmodule
