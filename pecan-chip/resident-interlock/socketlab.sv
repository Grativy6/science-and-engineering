// Same selection rule in two places. The live port reads today's bit.
// A history lookup reads the saved bit for that particular turn.
module socket_pick(input wire newer,old_ok,new_ok,output wire selected);
    wire old_side,left,right;
    nand(old_side,newer,newer);
    nand(left,old_ok,old_side);
    nand(right,new_ok,newer);
    nand(selected,left,right);
endmodule

// Fixed trust boundary. An external verifier supplies the identity that
// signed this exact packet, authenticated replacement events and the
// committed enrollment on restore. No lamp can supply these control bits.
// Identity 0 unknown, 1 original A, 2 successor A, 3 unchanged B.
module socket_reader #(parameter W=128)(
    input wire clk,run,restore,owner_change,arm,release_req,cancel,offer,
    input wire [1:0] target,identity,source,for_lamp,
    input wire [W-1:0] challenge,returned_turn,
    input wire [4:0] observed,
    input wire history_ok,at_issue,
    output wire past,live,change_now,accept,complete,confirmed,open,
    output wire [1:0] have,output wire [4:0] a,b,
    output reg current
);
    wire old_ok=identity==1 && source==1;
    wire new_ok=identity==2 && source==1;
    wire steady=identity==3 && source==2;
    wire a_now,a_then;
    socket_pick now(current,old_ok,new_ok,a_now);
    socket_pick then_saved(at_issue,old_ok,new_ok,a_then);
    assign change_now=run && owner_change && !current;
    always @(posedge clk)begin
        if(!run)current<=restore;
        else if(change_now)current<=1;
    end
    assign past=history_ok && (a_then || steady);
    assign live=run && !change_now && (a_now || steady);
    wire [1:0] signed_by=live ? source : 2'b00;
    lampname_check #(.W(W)) turn(.cancel(cancel || change_now),.*);
endmodule
