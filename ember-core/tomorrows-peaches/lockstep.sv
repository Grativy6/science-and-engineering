// Two readers see the same controls on every sample. The hidden member
// differs throughout, including on the protected memory read port.
module lockstep(
    input wire clk,reset_n,stop,request,input wire [3:0] code,
    input wire confirm,input wire [3:0] owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,bound,
    input wire [2:0] k,input wire [7:0] low,input wire write_done,
    output wire bad,answered,changed
);
    wire wa,wb,va,vb,ha,hb;
    wire [15:0] ma,mb;
    wire [11:0] na,nb;
    neighbor a(clk,reset_n,stop,request,code,confirm,owner_code,permit,
               allow_capacity,allow_move,bound,{k,1'b0,low},write_done,wa,na,,va,ha,ma);
    neighbor b(clk,reset_n,stop,request,code,confirm,owner_code,permit,
               allow_capacity,allow_move,bound,{k,1'b1,low},write_done,wb,nb,,vb,hb,mb);
    assign bad={va,ha,ma,wa}!={vb,hb,mb,wb} ||
        (wa && (na[8] || !nb[8] || {na[11:9],na[7:0]}!={nb[11:9],nb[7:0]}));
    assign answered=va && !ha && ma==16'd3;
    assign changed=wa && write_done;
endmodule
