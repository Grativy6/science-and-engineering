// Lamp-end contact. Only the earlier PECAN controller can request light.
// CUT 0 remembers every dropout after a vote. 1 is the original outlet.
// 2 uses the current contact as a live clear. 3 masks only the output.
module atlamp_gate #(parameter integer CUT=0)(
    input wire clk,valid,arm,window_open,request,keep_a,keep_b,local_ok,
    input wire [5:0] selected,
    output wire gate_ok,output wire [5:0] lamp
);
    wire healthy=valid && local_ok;
    reg intact,a,b;
    always @(posedge clk or negedge healthy)begin
        if(!healthy)intact<=0;
        else if(arm)intact<=1;
        else if(!window_open || a || b)intact<=0;
    end
    assign gate_ok=CUT==0 ? healthy && intact : CUT==1 ? 1'b1 : local_ok;
    wire clear_path=(CUT==0 || CUT==2) ? gate_ok : 1'b1;
    wire enable_a=keep_a && clear_path;
    wire enable_b=keep_b && clear_path;
    always @(posedge clk or negedge enable_a)
        if(!enable_a)a<=0; else a<=request && selected==1;
    always @(posedge clk or negedge enable_b)
        if(!enable_b)b<=0; else b<=request && selected==8;
    wire visible=CUT!=3 || local_ok;
    assign lamp={2'b0,b && visible,2'b0,a && visible};
endmodule
