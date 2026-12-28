// Seven-cell controller only. Limit is 18 + seven = 25 sampled edges
// after approval. Charge the number of additional clocks forced by this
// edge, including an extra read when the second sample is interrupted.
// STYLE 0: reuse review age. STYLE 1: independent elapsed time and lower
// bound. STYLE 2: wrong penalty on a retry. STYLE 3: renew on every pulse.
// STYLE 4: original unbounded path.
module ink_deadline #(parameter integer STYLE=0)(
    input wire clk,run,confirm,sealing,storage_done,ack,readable,occupied,
    input wire [6:0] program_bit,input wire [3:0] storage_stage,
    input wire [1:0] step,input wire [2:0] credit,
    output wire expiry,output reg [1:0] cost,output wire renew
);
    localparam [3:0] FREE=2,ISSUE=3,WAIT_ACK=4,READ1=5,READ2=6;
    wire valid_read=readable && !occupied && !ack;
    assign renew=(STYLE==3 && |program_bit);
    always @* begin
        cost=0;
        if(sealing && !storage_done && STYLE!=1 && STYLE!=4)case(storage_stage)
            ISSUE:if(program_bit==0)cost=1;
            WAIT_ACK:if(!ack)cost=1;
            READ1:if(!valid_read)cost=1;
            READ2:if(!valid_read)cost=STYLE==2?1:2;
            default:cost=0;
        endcase
    end
    generate if(STYLE==1)begin: elapsed_time
        reg [4:0] elapsed;
        reg [4:0] remaining;
        wire [4:0] count=5'd16-{1'b0,step,2'b00};
        always @(posedge clk or negedge run)begin
            if(!run)elapsed<=0;
            else if(confirm)elapsed<=0;
            else if(sealing && elapsed<25)elapsed<=elapsed+1'b1;
        end
        // Remaining edges after this one, including the final decision.
        always @* case(storage_stage)
            FREE:remaining=17;
            ISSUE:remaining=(|program_bit)?count:count+1'b1;
            WAIT_ACK:remaining=ack?count-1'b1:count;
            READ1:remaining=valid_read?count-2:count-1'b1;
            READ2:remaining=valid_read?count-3:count-1'b1;
            default:remaining=0;
        endcase
        assign expiry=run && sealing && !storage_done &&
                      ({1'b0,elapsed}+6'd1+remaining>6'd25);
    end else begin: short_counter
        assign expiry=run && sealing && !storage_done && ({1'b0,cost}>credit);
    end endgenerate
endmodule
