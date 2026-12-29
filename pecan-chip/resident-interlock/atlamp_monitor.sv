// Formal event observer. Clock and contact are independent inputs.
// clk2fflogic gives each ordered input change an observation point.
module atlamp_monitor #(parameter integer CUT=0,TEST=0)(
    input wire clk,power,contact,arm,request,window_open,allow_a,allow_b,
    input wire [5:0] selected, output wire bad
);
    reg init=0;
    wire valid=init && power;
    wire local_ok=init && contact;
    wire keep_a=valid && allow_a;
    wire keep_b=valid && allow_b;
    wire gate_ok,unused;
    wire [5:0] lamp,original;
    atlamp_gate #(.CUT(CUT)) here(.*);
    atlamp_gate #(.CUT(1)) there(.lamp(original),.gate_ok(unused),.*);
    reg prev_clock=0,prev_arm=0,prev_request=0,prev_ok=0,ever=0;
    reg [5:0] prev_lamp=0,prev_card=0;
    reg voted=0,dropped=0;
    wire rising=clk && !prev_clock;
    wire start=|(lamp & ~prev_lamp);
    wire good=valid && local_ok;
    // History of a valid earlier arm with no subsequent contact loss.
    // Ignore internal gate registers. A clock edge consumes prior inputs.
    always @($global_clock)begin
        init<=1;prev_clock<=clk;prev_arm<=arm;prev_request<=request;
        prev_card<=selected;prev_ok<=good;prev_lamp<=lamp;
        if(!good)voted<=0;
        else if(rising && prev_arm && prev_ok)voted<=1;
        if(|lamp)ever<=1;
        if(ever && !local_ok)dropped<=1;
    end
    wire extra=|(lamp & ~original);
    wire wrong= (|lamp && (!good || !voted || !gate_ok)) ||
        (start && (!rising || !prev_request || !prev_ok || prev_card!=lamp)) ||
        (lamp!=0 && lamp!=1 && lamp!=8) || extra;
    assign bad=init && (TEST==0 ? wrong :
        TEST==1 ? start && lamp==1 && voted :
        TEST==2 ? start && lamp==8 && voted :
        TEST==3 ? prev_lamp!=0 && !rising && !local_ok && lamp==0 && |original :
        TEST==4 ? dropped && good && !voted && |original && lamp==0 :
        TEST==5 ? dropped && good && start && !rising :
        TEST==6 ? dropped && good && !voted && start && rising :
        TEST==7 ? !local_ok && |lamp : 1'b0);
endmodule
