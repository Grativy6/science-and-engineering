// Test harness only. Observe the wide reader and independently compare the
// original chip on the exact subset where one pair suffices. Neither trial
// emits to an actual recipient. Lane selection is a bench input.
module fixture(
    input wire clk,reset_n,stop,bound,
    input wire request,input wire [3:0] code,
    input wire confirm,input wire [3:0] owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,
    input wire source_quiet,source_bound,input wire [127:0] offer,
    input wire [127:0] saved,input wire write_done,
    output wire old_enabled,write_enable,output wire [127:0] new_word,
    output wire [7:0] private_count,output wire [2:0] private_capacity,
    output wire visible,held,output wire [15:0] word,
    output reg convertible, output reg [11:0] packed_pair,
    input wire small_mode,input wire [11:0] small_store,
    output wire small_write,output wire [11:0] small_next,output wire [7:0] real_value,
    output wire small_visible,small_held,output wire [15:0] small_answer
);
    listener reader(clk,reset_n && !small_mode,stop,bound,request,code,confirm,owner_code,
      permit,allow_capacity,allow_move,source_quiet,source_bound,offer,saved,write_done,
      old_enabled,write_enable,new_word,private_count,private_capacity,visible,held,word);
    integer j;
    reg [7:0] lo,hi;
    // Convert only a validated, compiled record. The legacy enrollment
    // function based on today's parity is deliberately never called.
    always @* begin
        convertible=offer[127:124]==9 && offer[123:121]!=0;
        packed_pair=0;
        for(j=0;j<7;j=j+1)begin
            lo=offer[16*j+:8]; hi=offer[16*j+8+:8];
            if(offer[123:121]==j[2:0]+3'd1)begin
                if(lo>=hi || hi-lo!=1 ||
                   (offer[120:113]!=lo && offer[120:113]!=hi))convertible=0;
                packed_pair={offer[123:121],offer[120:113]==hi,lo};
            end else if({hi,lo}!=16'h00ff)convertible=0;
        end
        if(!convertible)packed_pair=0;
    end
    neighbor original(clk,reset_n && small_mode,stop,request,code,confirm,owner_code,
        permit,allow_capacity,allow_move,bound,small_store,write_done,
        small_write,small_next,real_value,small_visible,small_held,small_answer);
endmodule
