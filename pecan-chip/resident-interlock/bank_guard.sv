// Synchronous observer at the physical memory cut. A write request is
// compared to two actual write indications and the physical pair address.
// If the evidence is sampled too early it cannot reveal a dropped write.
// phase 0: previous bank is invalid, write bank 1
// phase 1: previous bank is 1, write bank 0
// phase 2: previous bank is 0, write bank 1
module bank_guard #(parameter integer EXACT=1)(
    input wire clk,reset_n,advance,request,ack_h,ack_c,
    input wire [12:0] write_addr,
    input wire use_prev,use_new,use_cell,hbank,cbank,
    input wire [11:0] hrow,crow,job,col,
    output wire bad_now,output reg lost,output reg [11:0] filled,
    output reg [1:0] position
);
    localparam [11:0] COUNT=2492;
    wire previous=position==1,established=position!=0;
    wire [12:0] expected_write=(previous?13'd0:13'd2492)+{1'b0,filled};
    wire write_bad=request!=ack_h || request!=ack_c ||
        (request && (advance || filled>=COUNT || write_addr!=expected_write));
    wire age_bad=(use_prev && (!established || hbank!=previous || hrow>=COUNT)) ||
        (use_new && (hbank==previous || hrow>=filled)) ||
        (use_cell && (!established || cbank!=previous || crow>=COUNT)) ||
        (use_new && use_prev) || (advance && filled!=COUNT);
    // Independently derive the intended row from matrix geometry. Keep
    // this second path separate from the memory's final address selector.
    wire [11:0] old_row=job<1284 ? col-12'd137 : col-12'd1;
    wire [11:0] new_row=job<2492 ? col:col+12'd1284;
    wire row_bad=(use_prev && hrow!=old_row) || (use_new && hrow!=new_row) ||
                 (use_cell && crow!=job) || (request && filled!=job);
    assign bad_now=reset_n && (lost || write_bad || age_bad || (EXACT && row_bad));
    always @(posedge clk) begin
        if(!reset_n)begin position<=0;filled<=0;lost<=0;end
        else if(bad_now)lost<=1;
        else if(advance)begin position<=position==1?2:1;filled<=0;end
        else if(request)filled<=filled+1'b1;
    end
endmodule
