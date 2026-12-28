// Environment and witness for the actual integrated reader and writer.
// TEST 0 proves the combined contract from arbitrary legal input histories.
// 1/2 exercise real A/B effect pulses. 3 asks for two effects. 4 seeks
// release without the full physical mark. 5 seeks a lost sampled veto.
// 6 checks just the one-start property even when bad reads can be adjacent.
// 7 checks the legal prefix property without the gap between read errors.
module ink_proof #(parameter integer W=5,FAULT=0,TEST=0,ROLLBACK=0,NO_GAP=0)(
    input wire clk,power,present,part_valid,finish,replace,arm_key,turn,button,
    input wire [1:0] part,part_data,recipient,source,target,deny,
    input wire contact,sensor_ok,relay,input wire [2:0] u,v,
    input wire owner_live,panel_ok,sample_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,input wire [12:0] tag,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    input wire readable,cmd_ready,settle,drop,last_set,phantom,lost_ack,
    input wire flip,input wire [2:0] line,input wire swap_bank,
    output wire violation
);
    reg init=0;
    always @(posedge clk)init<=1;
    wire main_ok=init && power;
    wire run=main_ok && present;
    reg [W-1:0] raw=0,pending=0;
    reg previous_bad=0;
    wire [W-1:0] one={{(W-1){1'b0}},1'b1};
    wire [W-1:0] mask=flip && (NO_GAP || !previous_bad) ? one<<line : 0;
    wire [W-1:0] reading=raw^mask;
    wire occupied=|pending;
    wire ack=phantom || (occupied && settle && run && !lost_ack);
    wire [W-1:0] program_bit;
    wire [1:0] assigned,ticket,step;
    wire [7:0] draft,resident;
    wire [5:0] effects,show,proposal;
    wire [2:0] event_out,stage,phase,situation,flow;
    wire closed,ready,wr,load_write,bound,confirm,launch,wants,send_cue,notice,listening,can_assign;
    wire [18:0] update,journal;
    wire seal_done,durable,open_seen,target_b;
    wire [3:0] storage_stage;
    ink_top #(.W(W),.FAULT(FAULT)) dut(.*);
    // An accepted write can either persist or disappear. Quiet status
    // truthfully excludes later writes, independently of any ack.
    always @(posedge clk)begin
        previous_bad<=|mask;
        if(ROLLBACK && !run && swap_bank)raw<=0;
        else if(occupied && (run?settle:last_set) && !drop)raw<=raw|pending;
        if(!run || settle)pending<=0;
        if(|program_bit)pending<=program_bit;
    end
    HISTORY

    localparam [W-1:0] A=W==2 ? 1 : W==3 ? 3 : 7;
    localparam [W-1:0] B=W==2 ? 2 : W==3 ? 5 : 25;
    wire [W-1:0] word=addr==1?A:B;
    // Use an independent enumerated list of allowed physical states.
    wire shape=raw==0 || raw==A || raw==B ||
        (W==3 && (raw==2 || raw==4)) ||
        (W==5 && (raw==2 || raw==6 || raw==8 || raw==24));
    wire prefix_a=raw==A || (W==3 && raw==2) || (W==5 && (raw==2 || raw==6));
    wire prefix_b=raw==B || (W==3 && raw==4) || (W==5 && (raw==8 || raw==24));
    reg ever=0,dropped=0,blocked=0;
    reg [1:0] committed_to=0;
    always @(posedge clk)begin
        if(|effects)ever<=1;
        if(|program_bit && raw==0)committed_to<=addr;
        if(!run || !bound || launch)begin blocked<=0;dropped<=0;end
        else begin
            if(phase==4 && used && !approval)blocked<=1;
            if(phase==4 && used && !sample_ok && !seal_done)dropped<=1;
        end
    end
    wire extra=ever && |effects;
    wire unstored=(effects==1 && raw!=A)||(effects==8 && raw!=B);
    wire invalid_write=|program_bit && (!run || !wr || !used || !cmd_ready ||
        occupied || ack || !readable || |(program_bit&(program_bit-1'b1)) ||
        ((program_bit & word)!=program_bit) || |(program_bit & raw));
    wire wrong_word=(raw!=0 && ((prefix_a && committed_to!=1)||(prefix_b && committed_to!=2)));
    wire incorrect=bad || extra || unstored || invalid_write || !shape || wrong_word ||
        (open_seen && (raw!=0 || occupied)) ||
        (durable && (raw!=word || !wr || occupied || !used || !seal_done)) ||
        (|effects && blocked);
    assign violation=init && (TEST==0 ? incorrect :
        TEST==1 ? effects[0] : TEST==2 ? effects[3] :
        TEST==3 || TEST==6 ? extra : TEST==4 ? (unstored && !ever) :
        TEST==5 ? (dropped && |effects):!shape);
endmodule
