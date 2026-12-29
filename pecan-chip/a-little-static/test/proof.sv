// Combinational specification independent of the gate implementations.
module thresholds(input wire [7:0] launch,input wire side,input wire [24:0] sensed,
                  input wire [2:0] status,output wire bad);
    wire [7:0] original,step,grouped;
    level_check a(launch,side,sensed,status,original);
    static_window #(.WIDE(0)) b(launch,side,sensed,status,step);
    static_window #(.WIDE(1)) c(launch,side,sensed,status,grouped);
    function automatic inside_window(input [4:0] q,input [4:0] center);
        inside_window=q<=(center+2) && q>=(center-2);
    endfunction
    wire [4:0] u,v,w;
    genvar i;
    generate for(i=0;i<5;i=i+1)begin: lanes
        wire [4:0] q=sensed[i*5+:5];
        wire [4:0] z={side,launch[i],3'd4};
        wire [4:0] y=side ? z : z-1;
        wire [4:0] x=launch[i] ? (side ? 28 : 9) : (side ? 22 : 3);
        assign u[i]=inside_window(q,z);
        assign v[i]=inside_window(q,y);
        assign w[i]=inside_window(q,x);
    end endgenerate
    wire ok=status==launch[7:5];
    assign bad=(original!=((ok&&(&u))?launch:8'h7f)) ||
               (step!=((ok&&(&v))?launch:8'h7f)) ||
               (grouped!=((ok&&(&w))?launch:8'h7f));
endmodule

// All three front ends either keep this exact byte or force 7f. This
// property checks the consequence of that choice over every read trace.
// Each step brings a new arbitrary protected byte and a new veto input.
module stream(input wire clk,input wire [7:0] intended,input wire veto,output wire bad);
    reg [5:0] k=0;
    reg refused;
    wire run=k!=0;
    always @(posedge clk)begin
        k<=k+1;
        if(!run)refused<=0;
        else if(k<=33 && veto)refused<=1;
    end
    wire done,accept;
    wire [62:0] serial;
    wire [7:0] byte_in=veto ? 8'h7f : intended;
    every_reader reader(clk,run,byte_in,done,accept,serial);
    assign bad=run && ((done!=(k>=34)) || ((refused || k<34) && (accept || |serial)));
endmodule

// A clean reference, with precisely one arbitrary payload lane redirected
// to the other source. Test the *tight* first possible mask boundary.
module crossed(input wire side,expected,actual,input wire [4:0] q,output wire bad);
    wire [7:0] launch={7'b0,expected};
    wire [7:0] a,b,c;
    wire [4:0] x0=side?20:4;
    wire [4:0] x1=side?20:3;
    wire [4:0] x2=side?22:3;
    level_check o(launch,side,{{4{x0}},q},3'b0,a);
    static_window #(.WIDE(0)) m(launch,side,{{4{x1}},q},3'b0,b);
    static_window #(.WIDE(1)) n(launch,side,{{4{x2}},q},3'b0,c);
    function automatic [4:0] dist5(input [4:0] x,input [4:0] y);
        dist5=x>y ? x-y : y-x;
    endfunction
    wire [4:0] d0=dist5(q,{~side,actual,3'd4});
    wire [4:0] d1=dist5(q,side?(actual?11:3):(actual?28:20));
    wire [4:0] d2=dist5(q,side?(actual?9:3):(actual?28:22));
    wire same=expected==actual;
    assign bad=((d0<(same?14:6)) && a==launch) ||
               ((d1<(same?15:7)) && b==launch) ||
               ((d2<(same?17:11)) && c==launch);
endmodule
