// Compute acceptable ranges with ordinary integer inequalities, independently
// of the two high bits and offset rule in level_check.
module level_proof(input wire [7:0] word,input wire side,input wire [24:0] q,
                   input wire [2:0] status,output wire bad);
    wire [7:0] actual;
    level_check target(word,side,q,status,actual);
    wire [4:0] fits;
    genvar i;
    generate for(i=0;i<5;i=i+1)begin: w
        wire [4:0] center=4+(side?16:0)+(word[i]?8:0);
        wire [4:0] v=q[5*i+:5];
        assign fits[i]=(v>=center-2) && (v<=center+2);
    end endgenerate
    assign bad=actual!=((( &fits) && status==word[7:5]) ? word : 8'h7f);
endmodule

// A splice occurs after the intended word is chosen. Only the fixture knows
// which lanes originate at the other port. Every digitizer offset is free.
module splice_proof(input wire [7:0] launched,input wire side,
    input wire [4:0] other,substitute,input wire [14:0] offsets, output wire bad);
    wire [4:0] values,within_band;
    wire [24:0] q;
    wire [7:0] echo,observed;
    genvar i;
    generate for(i=0;i<5;i=i+1)begin: lane
        wire [2:0] o=offsets[3*i+:3];
        assign within_band[i]=(o==2||o==3||o==4||o==5||o==6);
        assign values[i]=substitute[i]?other[i]:launched[i];
        assign q[5*i+:5]={side^substitute[i],values[i],o};
    end endgenerate
    byte_echo e(launched,{launched[7:5],values},echo);
    level_check s(launched,side,q,launched[7:5],observed);
    assign bad= (observed!=(((|substitute) || !(&within_band))?8'h7f:launched)) ||
                (echo!=((|(substitute & (launched[4:0]^other)))?8'h7f:launched));
endmodule

// Full time trace with fresh arbitrary control, data and level values
// on every tick. The monitor tracks discrepancies at the delivery point.
module trace(input wire clk,input wire [7:0] x,y,input wire [4:0] a,b,
    input wire [24:0] q,input wire [2:0] status,output wire bad);
    reg [5:0] k=0;
    reg lost;
    wire run=k!=0;
    wire legal=(&(a^b)) && !(|(a[4:1]^a[3:0]));
    wire [7:0] intended=b[0]?y:x;
    wire [4:0] seen,labels,window;
    genvar i;
    generate for(i=0;i<5;i=i+1)begin: slot
        assign seen[i]=q[5*i+3];
        assign labels[i]=q[5*i+4];
        wire [2:0] o=q[5*i+:3];
        assign window[i]=o!=0 && o!=1 && o!=7;
    end endgenerate
    wire hit=!legal || (| (labels^{5{b[0]}})) || !(&window) || {status,seen}!=intended;
    always @(posedge clk)begin
        k<=k+1;
        if(!run)lost<=0;
        else if(k<=33 && hit)lost<=1;
    end
    wire done,accept;
    wire [62:0] serial;
    wire [24:0] received=q;
    far_reader dut(clk,run,x,y,a,b,received,status,done,accept,serial);
    assign bad=run && (done!=(k>=34) || ((lost || k<34) && (accept || |serial)));
endmodule

// All coherent selections with exact signal centers preserve earlier behavior.
module clean(input wire clk,side,input wire [7:0] x,y,output wire bad);
    reg [5:0] k=0;
    wire run=k!=0;
    always @(posedge clk)k<=k+1;
    wire [7:0] intended=side?y:x;
    wire [24:0] q;
    genvar i;
    generate for(i=0;i<5;i=i+1)begin: slot
        assign q[5*i+:5]={side,intended[i],3'd4};
    end endgenerate
    wire [64:0] old_v,new_v,echo_v;
    every_reader old_read(clk,run,intended,old_v[64],old_v[63],old_v[62:0]);
    far_reader f(clk,run,x,y,{5{!side}},{5{side}},q,intended[7:5],new_v[64],new_v[63],new_v[62:0]);
    echo_reader e(clk,run,x,y,{5{!side}},{5{side}},intended,echo_v[64],echo_v[63],echo_v[62:0]);
    assign bad=run && (old_v!=new_v || old_v!=echo_v);
endmodule
