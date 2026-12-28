"""Clock options for a single private next-state network."""
from original import edges,change,need

FOUR="""
// Two input clocks, Q a quarter period behind I. There are four storage
// banks and a single combinational next-state function. The bank written
// at this event cancels the other three in the XOR representation.
module edge_bank #(parameter integer N=1)(
    input wire clk,quad,reset_n,primed,
    input wire [N-1:0] next_value,output wire [N-1:0] value
);
    reg [N-1:0] a,b,c,d;
    always @(posedge clk or negedge reset_n)
        if(!reset_n)a<='0;else a<=next_value ^ b ^ c ^ d;
    always @(posedge quad or negedge reset_n)
        if(!reset_n)b<='0;else if(primed)b<=next_value ^ a ^ c ^ d;
    always @(negedge clk or negedge reset_n)
        if(!reset_n)c<='0;else if(primed)c<=next_value ^ a ^ b ^ d;
    always @(negedge quad or negedge reset_n)
        if(!reset_n)d<='0;else if(primed)d<=next_value ^ a ^ b ^ c;
    assign value=(a ^ b) ^ (c ^ d);
endmodule
"""


def private(name,s,bits,rate):
    need(rate in (2,4),"clock choice")
    s=edges.ddr.translate(name,s,bits)
    if rate==2:return s
    if name=="prefix.sv":
        s=change(s,edges.ddr.BANK,"")
        s=s.replace(".clk(clk),.reset_n(reset_n)",".clk(clk),.quad(quad),.reset_n(reset_n)")
    s=s.replace("input wire clk,reset_n","input wire clk,quad,reset_n")
    s=s.replace("(clk,reset_n,primed,","(clk,quad,reset_n,primed,")
    return s+(FOUR if name=="prefix.sv" else "")


def top(s,rate):
    s=edges.top(s,True)
    if rate==2:return s
    s=change(s,"input wire clk,reset_n","input wire clk,quad,reset_n")
    need(s.count(".clk(clk),.reset_n(reset_n)")==2,"private clock consumers")
    s=s.replace(".clk(clk),.reset_n(reset_n)",".clk(clk),.quad(quad),.reset_n(reset_n)")
    s=change(s,"    reg late;","""    reg late,q_rise,q_fall;
    always @(posedge quad or negedge reset_n)
        if(!reset_n)q_rise<=0;
        else if(started && !accepted && !refused && changed)q_rise<=1;
    always @(negedge quad or negedge reset_n)
        if(!reset_n)q_fall<=0;
        else if(started && !accepted && !refused && changed)q_fall<=1;""")
    return change(s,"!late && !changed","!late && !q_rise && !q_fall && !changed")
