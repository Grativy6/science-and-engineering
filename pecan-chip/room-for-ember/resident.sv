// Room for Ember. One fixed, synthetic four-entry resident, no loader.
// D9, E1, 31 and the action table are public literals, not credentials.
// UI is a fixture for independent local wires. Keep the private panel
// physically separate from any draft transport in a real implementation.
module tt_um_pecan_ember(
    input wire [7:0] ui_in, output wire [7:0] uo_out,
    input wire [7:0] uio_in, output wire [7:0] uio_out, uio_oe,
    input wire ena, clk, rst_n
);
    ember_tile unit(.*);
endmodule

module ember_tile #(
    parameter [7:0] DEVICE=8'hd9, RESIDENT=8'he1, REVISION=8'h31,
    parameter [7:0] IMAGE=8'h24
)(
    input wire [7:0] ui_in, output wire [7:0] uo_out,
    input wire [7:0] uio_in, output wire [7:0] uio_out, uio_oe,
    input wire ena, clk, rst_n
);
    localparam DEV=0, NAME=1, REV=2, GRANT=3, LOAD=4, READY=5, LIVE=6, HALT=7;
    wire run=ena && rst_n;
    wire replace_a=ui_in[7], withdraw=ui_in[6], approve=ui_in[5];
    wire [1:0] cue=ui_in[4:3];
    wire [2:0] op=ui_in[2:0];
    wire data=op==1, header=op==2, apply=op==3, name_byte=op==4, decide=op==5;
    assign uio_out=0;
    assign uio_oe=0;

    // Independent output-only draft register. No draft bit feeds a grant.
    reg [7:0] draft;
    always @(posedge clk or negedge run)
        if(!run) draft<=0;
        else if(op==7) draft<=uio_in;

    reg [2:0] state;
    reg [1:0] named;
    reg second,clearing;
    wire [1:0] slot=second ? 2'd2 : 2'd1;
    wire [1:0] action=IMAGE[{cue,1'b0}+:2];
    wire blink_intent=action==2'b01;
    wire [7:0] expected=state==DEV ? DEVICE : state==NAME ? RESIDENT : REVISION;
    wire good_grant=uio_in[7:2]=={4'hb,slot} && (uio_in[1:0]==1 || uio_in[1:0]==2);
    wire good_name=state<GRANT ? uio_in==expected : state==GRANT && good_grant;
    wire live=state==LIVE;
    wire [3:0] phase;
    wire lamp,writing,issued,complete,confirmed,open,current;
    wire [1:0] have;
    wire [4:0] a,b;
    reg [3:0] image;
    reg [7:0] meta;
    reg [4:0] bytes;
    reg nonzero,mismatch,prior_lamp;
    reg [127:0] shift;
    wire rx=live && open;
    wire rearm=decide && live && complete && !second && image==4'h3 &&
        !approve && cue==0 && uio_in==8'h52;
    // A high level arriving early is not a fresh press. After the common
    // decision edge, a single lost sample ends the turn, even if restored.
    wire request_edge=state==READY && decide && approve && blink_intent;
    wire bad_panel=live ? (!approve && !rearm) :
        (!request_edge && (approve || cue!=0));
    wire bad_op=(data && (!(state==LOAD || rx) || bytes==16)) ||
        (header && !rx) ||
        (apply && (!(state==LOAD || rx) || bytes!=16 ||
                   (state==LOAD && (!nonzero || uio_in!=0)))) ||
        (name_byte && !good_name) ||
        (decide && !request_edge && !rearm);
    wire stop=withdraw || replace_a || state==HALT || bad_panel || bad_op;
    wire take=run && request_edge && !stop;
    wire arm=apply && state==LOAD && !stop;
    wire offer=apply && rx && !stop;
    always @(posedge clk or negedge run)begin
        if(!run)begin
            state<=DEV;named<=0;second<=0;clearing<=0;
        end else begin
            clearing<=0;
            if(stop)state<=HALT;
            else if(rearm)begin
                second<=1;state<=DEV;clearing<=1;named<=0;
            end else if(name_byte)begin
                state<=state+1'b1;
                if(state==GRANT)named<=uio_in[1:0];
            end else if(arm)state<=READY;
            else if(take)state<=LIVE;
        end
    end

    // Exactly sixteen bytes. An Apply is always a separate later edge.
    // Hold one full challenge and rotate the ORIGINAL bytes through retries.
    always @(posedge clk)begin
        if(run && data && !stop)
            shift<={shift[119:0],live ? shift[127:120] : uio_in};
    end
    always @(posedge clk or negedge run)begin
        if(!run)begin
            bytes<=0;nonzero<=0;mismatch<=0;meta<=0;prior_lamp<=0;
        end else begin
            prior_lamp<=lamp;
            if(header && !stop)meta<=uio_in;
            if(data && !stop)begin
                bytes<=bytes+1'b1;
                if(|uio_in)nonzero<=1;
                if(live && shift[127:120]!=uio_in)mismatch<=1;
            end
            if(apply || rearm)begin bytes<=0;nonzero<=0;mismatch<=0;meta<=0;end
        end
    end

    // Only the admitted resident can issue or request. No pin stands for
    // "verified resident", a grant write or a manual release.
    wire [1:0] addr;
    wire stop_ack,may_reopen;
    pecan controller(.clk(clk),.reset(!run),.blocked(1'b0),.local_deny(stop),
        .local_issue(take),.local_reopen(1'b0),.request(live && !stop ? slot : 2'd0),
        .issue1({8{!image[0]}}),.seal1({8{!image[1]}}),
        .issue2({8{!image[2]}}),.seal2({8{!image[3]}}),
        .nv_done(writing),.writing(writing),.addr(addr),.lamp(lamp),
        .stop_ack(stop_ack),.drive_ack(issued),.may_reopen(may_reopen),.phase(phase));
    always @(posedge clk or negedge run)
        if(!run)image<=0;else if(writing)image[addr]<=1;

    // Restore the enrollment on a reset clock. For the second turn, clear
    // only the receipt logic. Keep both the current enrollment and marks.
    wire past,valid_source,change_now,accept;
    socket_reader #(.W(1)) checker_core(
        .clk(clk),.run(run && !clearing),.restore(run ? current : ui_in[0]),
        .owner_change(replace_a),.arm(arm),.release_req(lamp && !prior_lamp),
        .cancel(stop),.offer(offer),.target(named),.identity(meta[5:4]),
        .source(meta[3:2]),.for_lamp(meta[1:0]),.challenge(nonzero),
        .returned_turn(!mismatch),.observed(uio_in[4:0]),
        .history_ok(uio_in[6]),.at_issue(uio_in[7]),
        .past(past),.live(valid_source),.change_now(change_now),.accept(accept),
        .complete(complete),.confirmed(confirmed),.open(open),.have(have),
        .a(a),.b(b),.current(current));
    reg [3:0] event_bits;
    always @(posedge clk or negedge run)
        if(!run) event_bits<=0;
        else if(rearm)event_bits<=0;
        else if(apply)event_bits<={past,valid_source,change_now,accept};
    reg [6:0] status;
    always @* begin
        status={state==HALT,current,open,complete,confirmed,have};
        case(op)
            2:status={issued,writing,current,phase};
            3:status={open,complete,confirmed,event_bits};
            4:status={state,second,named,state==READY};
            5:status={state,phase};
            6:case(uio_in[3:0])
                1:status=DEVICE[6:0];
                2:status=RESIDENT[6:0];
                3:status=REVISION[6:0];
                4:status={3'b0,DEVICE[7],RESIDENT[7],REVISION[7],IMAGE[7]};
                5:status=IMAGE[6:0];
                6:status={state,image};
                7:status={state==HALT,live,bytes};
                8:status={issued,writing,current,phase};
                9:status={state,second,named,state==READY};
                10:status={have,a};
                11:status={have,b};
                12:status={open,complete,confirmed,event_bits};
                13:status=draft[6:0];
                14:status={6'b0,draft[7]};
                default:status={state==HALT,current,open,complete,confirmed,have};
            endcase
            7:status=draft[6:0];
            default:status={state==HALT,current,open,complete,confirmed,have};
        endcase
    end
    assign uo_out={lamp,status};
endmodule
