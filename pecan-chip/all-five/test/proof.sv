// Combinational cut. Independent oracle starts at lane zero and visits
// the remaining contacts. Arbitrary data AND status, including invalid.
module one_sample(input wire [7:0] x,y, input wire [4:0] a,b, output wire bad);
    wire [7:0] out;
    five_join dut(x,y,a,b,out);
    wire [4:0] exclusive=a^b;
    wire [3:0] transitions=a[4:1]^a[3:0];
    wire legal=(&exclusive) && !(|transitions);
    assign bad=out!=(legal ? (b[0] ? y : x) : 8'h7f);
endmodule

// One clean start, 33 input slots, one verdict and one extra hold.
// Source values, status bits and actual switch states are fresh inputs
// EACH tick. All 33 choices enter this same run, including repeated faults.
module frame(input wire clk,input wire [7:0] x,y,input wire [4:0] a,b,
             output wire bad);
    reg [5:0] k=0;
    reg lost;
    wire run=k!=0;
    wire legal=(&(a^b)) && !(|(a[4:1]^a[3:0]));
    always @(posedge clk)begin
        k<=k+1;
        if(!run)lost<=0;
        else if(k<=33 && !legal)lost<=1;
    end
    wire done,accept;
    wire [62:0] serial;
    wire [4:0] aa=a;
    wire [4:0] bb=b;
    all_five dut(clk,run,x,y,aa,bb,done,accept,serial);
    assign bad=run && (done!=(k>=34) || ((lost || k<34) && (accept || |serial)));
endmodule

// With one source at each step the reference is an ordinary byte mux.
// The choice is independent at every step and both status bytes are free.
module transparent(input wire clk,input wire [7:0] x,y,input wire side,output wire bad);
    reg [5:0] k=0;
    always @(posedge clk)k<=k+1;
    wire run=k!=0;
    wire done,accept;
    wire [62:0] serial;
    all_five dut(clk,run,x,y,{5{!side}},{5{side}},done,accept,serial);
    wire old_done,old_accept;
    wire [62:0] old_serial;
    every_reader original(clk,run,side?y:x,old_done,old_accept,old_serial);
    assign bad=run && ({done,accept,serial}!={old_done,old_accept,old_serial});
endmodule

// Stronger check of the internal refusal byte. One arbitrary bit upset
// on each denied byte, anywhere within a burst, must still veto the frame.
module upset(input wire clk,input wire [7:0] data,input wire denied,
             input wire [3:0] fault,output wire bad);
    reg [5:0] k=0;
    reg lost;
    always @(posedge clk)begin
        k<=k+1;
        if(k==0)lost<=0;
        else if(k<=33 && denied)lost<=1;
    end
    wire [7:0] byte_in=denied ? (8'h7f^(8'd1<<fault)) : data;
    wire done,accept;
    wire [62:0] serial;
    every_reader desk(clk,k!=0,byte_in,done,accept,serial);
    assign bad=(k>0) && (done!=(k>=34) ||
          ((k<34 || lost) && (accept || |serial)));
endmodule
