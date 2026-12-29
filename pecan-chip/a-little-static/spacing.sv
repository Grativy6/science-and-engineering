// Two experimental alternatives to the frozen 4/12/20/28 level_check.
// Both require a matched transmitter. Select the mapping at synthesis.
module static_window #(parameter WIDE=0)(
    input wire [7:0] launched,input wire selected_b,
    input wire [24:0] samples,input wire [2:0] status_seen,
    output wire [7:0] checked_byte
);
    wire [4:0] good;
    genvar i;
    generate for(i=0;i<5;i=i+1)begin: lane
        wire [4:0] q=samples[5*i+:5];
        // Endpoints are 3 and 28. Inner levels are 11/20 or 9/22.
        wire fits_a0=q>=1 && q<=5;
        wire fits_a1=WIDE ? (q>=7 && q<=11) : (q>=9 && q<=13);
        wire fits_b0=WIDE ? (q>=20 && q<=24) : (q>=18 && q<=22);
        wire fits_b1=q>=26 && q<=30;
        assign good[i]=selected_b ? (launched[i]?fits_b1:fits_b0)
                                   : (launched[i]?fits_a1:fits_a0);
    end endgenerate
    assign checked_byte=(&good && status_seen==launched[7:5]) ? launched : 8'h7f;
endmodule

module spaced_reader #(parameter WIDE=0)(
    input wire clk,run,input wire [7:0] port_a,port_b,
    input wire [4:0] enable_a,enable_b,input wire [24:0] samples,
    input wire [2:0] status_seen,output wire done,accept,output wire [62:0] serial
);
    wire [7:0] ref_byte,checked_byte;
    five_join original(port_a,port_b,enable_a,enable_b,ref_byte);
    static_window #(.WIDE(WIDE)) w(ref_byte,enable_b[0],samples,status_seen,checked_byte);
    every_reader desk(clk,run,checked_byte,done,accept,serial);
endmodule

module step7(input wire clk,run,input wire [7:0] port_a,port_b,
    input wire [4:0] enable_a,enable_b,input wire [24:0] samples,
    input wire [2:0] status_seen,output wire done,accept,output wire [62:0] serial);
    spaced_reader #(.WIDE(0)) core(.*);
endmodule
module step11(input wire clk,run,input wire [7:0] port_a,port_b,
    input wire [4:0] enable_a,enable_b,input wire [24:0] samples,
    input wire [2:0] status_seen,output wire done,accept,output wire [62:0] serial);
    spaced_reader #(.WIDE(1)) core(.*);
endmodule
