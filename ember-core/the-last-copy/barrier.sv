// The Last Copy. Exclusive reader A, one protected route, six fixed stores.
// No count timeout, declaration from the writer or cached attestation can wrap.
// A hard fence closes every admission path before the first erasure.
module clear_barrier(
    input wire clk,reset_n,recycle,neutral,settled,at_limit,at_zero,
    input wire readable,erase_done,word_done,
    input wire [5:0] online,dirty,
    output wire run,traffic,zero_gen,wrap_commit,
    output wire [5:0] erase,
    output wire fault,
    output reg [5:0] checked,
    output reg [2:0] state
);
    localparam BOOT=0,NORMAL=1,ERASE=2,CHECK=3,COMMIT=4,CONFIRM=5,HOLD=6;
    reg [2:0] index;
    wire installed=(&online) && readable;
    assign run=reset_n && installed && state==NORMAL;
    wire begin_clear=run && recycle && settled && at_limit;
    assign traffic=run && !begin_clear;
    assign fault=reset_n && state==HOLD;
    wire stable=reset_n && installed && at_limit;
    assign erase=(stable && state==ERASE)?(6'b000001<<index):6'b0;
    // Require live readback of the entire population at the write edge.
    assign zero_gen=stable && state==COMMIT && (&checked) && !(|dirty);
    assign wrap_commit=zero_gen && word_done;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin state<=BOOT;index<=0;checked<=0;end
        else if(!installed && state!=BOOT)state<=HOLD;
        else case(state)
            BOOT:begin
                checked<=0;index<=0;
                if(installed && neutral && !recycle)state<=NORMAL;
            end
            NORMAL:if(begin_clear)begin state<=ERASE;index<=0;checked<=0;end
            ERASE:if(!stable)state<=HOLD;else if(erase_done)state<=CHECK;
            CHECK:begin
                if(!stable || index>=6 || dirty[index])state<=HOLD;
                else begin
                    checked[index]<=1;
                    if(index==5)state<=COMMIT;
                    else begin index<=index+1'b1;state<=ERASE;end
                end
            end
            COMMIT:if(!zero_gen)state<=HOLD;else if(word_done)state<=CONFIRM;
            CONFIRM:if(!at_zero || (|dirty))state<=HOLD;else state<=BOOT;
            default:state<=HOLD;
        endcase
    end
endmodule

// Persistent, directly observed buffers. One immutable frame is a presence
// bit, a protected 37-bit label and thirteen nine-bit symbols. Readback
// tests all bits even if a presence bit says "empty".
module six_buffers(
    input wire clk,traffic,erase_done,
    input wire [5:0] erase,write_mask,
    input wire [154:0] word_in,
    input wire [2:0] read_index,
    output wire [5:0] dirty,
    output wire [154:0] word_out
);
    reg [154:0] cells[0:5];
    assign word_out=read_index<6 ? cells[read_index]:155'd0;
    genvar i;
    generate for(i=0;i<6;i=i+1)begin: bank
        initial cells[i]=0;
        assign dirty[i]=|cells[i];
        always @(posedge clk)begin
            if(erase[i] && erase_done)cells[i]<=0;
            else if(traffic && write_mask[i])cells[i]<=word_in;
        end
    end endgenerate
endmodule
