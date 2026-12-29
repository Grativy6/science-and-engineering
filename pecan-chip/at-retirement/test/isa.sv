// Compare the first instruction from reset with the old core for
// every binary encoding. Check the new behavior separately for 9000.
module isa;
    reg clk=0,reset_n=0;
    reg [15:0] instruction;
    wire [31:0] load_data=32'h3f800000;
    wire [7:0] pc,opc;
    wire [8:0] address,oad;
    wire write_en,halted,trap,issued,retire_offer,fault_now;
    wire [31:0] store_data,accumulator,os,oa;
    wire ow,oh,ot;
    reg at_open=1,at_capture=0;
    ember_core old(clk,reset_n,opc,instruction,oad,load_data,ow,os,oh,ot,oa);
    ember_offer_core now(.running(1'b1),.stall(1'b0),.kill(1'b0),.*);
    integer i,j;
    task tick;begin #3;clk=1;#3;clk=0;#4;end endtask
    initial begin
        for(i=0;i<65536;i=i+1)begin
            reset_n=0;instruction=i;at_open=1;at_capture=0;tick;
            reset_n=1;#2;
            if({address,write_en,store_data}!=={oad,ow,os})$fatal(1,"bus %h",instruction);
            if(issued!==(i==36864) || retire_offer!==0)$fatal(1,"issue %h",instruction);
            tick;
            for(j=0;j<8;j=j+1)if(old.r[j]!==now.r[j])$fatal(1,"reg");
            if(i!=36864)begin
                if({pc,halted,trap,accumulator}!=={opc,oh,ot,oa})$fatal(1,"regression %h",instruction);
                if(i>36864 && !trap)$fatal(1,"reserved %h",instruction);
            end else begin
                if(!ot || pc!==0 || halted || trap)$fatal(1,"decode");
                at_open=0;at_capture=1;#2;
                if(!retire_offer || write_en || issued)$fatal(1,"retire");
                tick;
                if(pc!==1 || halted || trap || retire_offer)$fatal(1,"one advance");
            end
        end
        $display("PASS 65536 first words, 65535 preserved, 4095 reserved 9xxx traps, one OFFER");$finish;
    end
endmodule
