// A lossless encoding for THIS controller contract only. The six output
// indicators are digital readbacks, not a measurement of human attention.
module panel_encode(input wire [5:0] surface,output reg [2:0] symbol);
    always @* case(surface)
      0:symbol=0;
      1:symbol=1;2:symbol=2;4:symbol=3;
      8:symbol=5;16:symbol=6;32:symbol=7;
      default:symbol=4;
    endcase
endmodule

module panel_decode(input wire [2:0] symbol,output reg [5:0] seen);
    always @* case(symbol)
      0:seen=0;
      1:seen=1;2:seen=2;3:seen=4;
      5:seen=8;6:seen=16;7:seen=32;
      default:seen=63;
    endcase
endmodule

// A trusted reference must reach the comparator independently of faults
// on the lines being tested. A copy taken after a fault may falsely agree.
module panel_compare(input wire [5:0] surface,reference,output wire [1:0] symbol);
    assign symbol={|surface && surface==reference,|surface};
endmodule

module panel_classify(input wire [1:0] symbol,input wire [5:0] reference,output wire [5:0] seen);
    // 00 blank, 11 matches, 01 other. 10 is invalid and never blank.
    assign seen=symbol==0?0:symbol==3&&|reference?reference:6'b111111;
endmodule

module panel_link #(parameter integer CODE=0)(
    input wire [5:0] surface,reference,output wire [5:0] seen
);
    generate if(CODE==1)begin: literal
        wire [2:0] tag;
        panel_encode tx(surface,tag);
        panel_decode rx(tag,seen);
    end else if(CODE==2)begin: relative
        wire [1:0] tag;
        panel_compare tx(surface,reference,tag);
        panel_classify rx(tag,reference,seen);
    end else if(CODE==3)begin: merge_blank
        // Negative control. A wrong card becomes indistinguishable from blank.
        assign seen=(surface==reference)?reference:0;
    end else begin: direct
        assign seen=surface;
    end endgenerate
endmodule
