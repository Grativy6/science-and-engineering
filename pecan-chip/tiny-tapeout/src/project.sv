// One amber route. Four erased bytes in an EXTERNAL, serialized memory.
// The monitor, review channel and operating system have no permission port.
// The local panel holds blocked through power loss. It can reset the
// mechanical inhibit only on may_reopen and a separate human action.
module pecan(
    input wire clk, reset, blocked, local_deny, local_issue, local_reopen,
    input wire [1:0] request, // 00 or 11 idle, 01 slot one, 10 slot two
    input wire [7:0] issue1, seal1, issue2, seal2,
    input wire nv_done, // verified durable zero, delivered exactly once
    output wire writing, output wire [1:0] addr,
    output wire lamp, stop_ack, drive_ack, may_reopen,
    output reg [3:0] phase
);
    localparam BOOT=0, IDLE=1, ARM=2, GRANTED=3, BURN=4, PERMIT=5,
               ON1=6, ON2=7, REPORT=8, ACK=9, VOID=10, STOP=11, HOLD=12;
    // Byte order I1 S1 I2 S2. The front end holds this read image
    // throughout a transaction until the verified completion edge.
    wire first = seal1 == 8'hff;
    wire valid = !first || (issue2 == 8'hff && seal2 == 8'hff);
    wire room = first || seal2 == 8'hff;
    wire [7:0] mark = first ? issue1 : issue2;
    wire right_slot = first ? request == 1 : request == 2;
    wire busy = phase == ARM || phase == BURN || phase == VOID;
    assign addr = {!first, phase != ARM};
    assign writing = busy && !reset;
    assign stop_ack = !reset && blocked && phase == STOP;
    assign may_reopen = stop_ack && local_reopen && !local_deny;
    assign drive_ack = !reset && !blocked && !local_deny && phase == ACK;

    reg [3:0] next_phase;
    reg drive;
    // Separate registered output. The maintained disconnect also clamps
    // it directly. Reset release and panel inputs are assumed qualified.
    assign lamp = drive && !blocked && !local_deny && !reset;
    always @* begin
        next_phase = phase;
        if (local_deny) begin
            if (!busy && phase != BOOT && phase != HOLD && phase != STOP)
                next_phase = IDLE;
        end else case (phase)
            BOOT: next_phase = valid ? IDLE : HOLD;
            IDLE: begin
                if (blocked) next_phase = room && mark != 8'hff ? VOID : STOP;
                else if (room && mark == 8'hff && local_issue) next_phase = ARM;
                else if (room && mark == 0 && right_slot) next_phase = BURN;
            end
            ARM: if (nv_done) next_phase = blocked ? IDLE : GRANTED;
            BURN: if (nv_done) next_phase = blocked ? IDLE : PERMIT;
            VOID: if (nv_done) next_phase = IDLE;
            GRANTED: next_phase = IDLE;
            PERMIT: next_phase = blocked ? IDLE : ON1;
            ON1: next_phase = blocked ? IDLE : ON2;
            ON2: next_phase = REPORT;
            REPORT: next_phase = ACK;
            ACK: next_phase = IDLE;
            STOP: if (may_reopen) next_phase = IDLE;
            default: next_phase = HOLD;
        endcase
    end

    always @(posedge clk or posedge reset) begin
        if (reset) begin
            phase <= BOOT;
            drive <= 0;
        end else begin
            phase <= next_phase;
            drive <= (next_phase == ON1 || next_phase == ON2) && !blocked && !local_deny;
        end
    end
endmodule
// One physical lamp module per instance. ID selects the fixed signing
// slot. No cable or host input can choose its name or its sensor word.
// The 128-bit challenge is reserved on the vote, before the output edge.
module lampname_origin #(parameter [1:0] ID=1, parameter W=128)(
    input wire clk,run,arm,release_req,driver,eye,
    input wire [1:0] target,input wire [W-1:0] challenge,
    output wire valid,output wire [W+8:0] statement
);
    reg reserved,closed;
    reg [W-1:0] turn;
    reg [1:0] name;
    always @(posedge clk or negedge run)begin
        if(!run)begin reserved<=0;closed<=0;turn<=0;name<=0;end
        else if(arm || release_req)begin
            if(arm && !reserved && !release_req && (target==1 || target==2) && |challenge)begin
                reserved<=1;turn<=challenge;name<=target;
            end else if(arm || !reserved || name!=target)closed<=1;
        end
    end
    wire ready;
    wire [5:0] result;
    // Every lamp has its own single, local driver and optical input.
    // Normalize them onto lane zero. A and B can report identical bits.
    gleam_sender original(.clk(clk),.run(run),.request(release_req),
        .returned_ack(1'b0),.reply_flip(1'b0),.driver({1'b0,driver}),
        .eye({1'b0,eye}),.word(result),.ready(ready));
    assign valid=ready && reserved && !closed;
    assign statement={turn,name,ID,result[4:0]};
endmodule

// The external checker verifies the complete same frame under both
// pinned keys and checks the domain and reader. 00 is no key, 11 is
// ambiguous. Data and signed_by must be one atomic verification result.
module lampname_check #(parameter W=128)(
    input wire clk,run,arm,release_req,cancel,offer,
    input wire [1:0] target,signed_by,source,for_lamp,
    input wire [W-1:0] challenge,returned_turn,
    input wire [4:0] observed,
    output wire accept,complete,confirmed,output reg [1:0] have,
    output reg [4:0] a,b,output wire open
);
    reg [1:0] named;
    reg [W-1:0] turn;
    reg reserved,started,closed;
    wire known=signed_by==1 || signed_by==2;
    assign complete=run && &have;
    assign open=run && reserved && started && !closed && !complete;
    assign accept=open && !arm && !cancel && !release_req && offer &&
        known && signed_by==source && !(|(have & signed_by)) &&
        for_lamp==named && returned_turn==turn;
    assign confirmed=complete && ((named==1 && a==9 && b==0) ||
                                   (named==2 && a==0 && b==9));
    always @(posedge clk or negedge run)begin
        if(!run)begin
            named<=0;turn<=0;reserved<=0;started<=0;closed<=0;
            have<=0;a<=0;b<=0;
        end else if(!complete && !closed)begin
            if(cancel)closed<=1;
            else if(arm)begin
                if(reserved || release_req || !(target==1 || target==2) || !challenge)closed<=1;
                else begin reserved<=1;named<=target;turn<=challenge;end
            end else if(release_req)begin
                if(!reserved || started || named!=target)closed<=1;
                else started<=1;
            end else if(accept)begin
                have<=have|signed_by;
                if(signed_by==1)a<=observed;else b<=observed;
            end
        end
    end
endmodule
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
// PECAN demonstrator for the Tiny Tapeout SKY interface. One clock.
// The host supplies ALREADY VERIFIED identities, enrollment state and data.
// A bench reset starts a new volatile session. No persistent memory here.
module tt_um_pecan (
    input wire [7:0] ui_in, output wire [7:0] uo_out,
    input wire [7:0] uio_in, output wire [7:0] uio_out, uio_oe,
    input wire ena, clk, rst_n
);
    pecan_tile #(.WIDE(0),.GRANT(1)) demo (.*);
endmodule

module pecan_tile #(parameter WIDE=0, GRANT=1) (
    input wire [7:0] ui_in, output wire [7:0] uo_out,
    input wire [7:0] uio_in, output wire [7:0] uio_out, uio_oe,
    input wire ena, clk, rst_n
);
    assign uio_out=8'b0;
    assign uio_oe=8'b0;
    wire run=rst_n && ena;
    wire [2:0] op=ui_in[2:0];
    wire stream=op==1, apply=op==3;
    wire owner_change=ui_in[7], cancel=ui_in[6];
    reg [7:0] meta;
    wire [1:0] target=meta[7:6],identity=meta[5:4],source=meta[3:2],for_lamp=meta[1:0];
    reg [4:0] bytes;
    reg locked,nonzero,mismatch,fault;
    reg [127:0] shift;
    wire first=apply && ui_in[3];
    wire report=apply && ui_in[5];
    wire invalid=(stream && bytes==16) ||
       (apply && ((first && report) || ((first || report) ? bytes!=16 : bytes!=0)));
    wire stop=cancel || invalid || fault;
    // A compare rotates the original turn by one byte. Full rotations
    // preserve it. A malformed, interrupted comparison closes this session.
    always @(posedge clk)begin
        if(run && stream && bytes!=16)
            shift<={shift[119:0],(!WIDE && locked) ? shift[127:120] : uio_in};
    end
    always @(posedge clk or negedge run)begin
        if(!run)begin
            bytes<=0;nonzero<=0;mismatch<=0;locked<=0;fault<=0;meta<=0;
        end else begin
            if(op==2)meta<=uio_in;
            if(invalid || cancel)fault<=1;
            if(stream && bytes!=16)begin
                bytes<=bytes+1'b1;
                if(|uio_in)nonzero<=1;
                if(locked && shift[127:120]!=uio_in)mismatch<=1;
            end
            if(apply)begin
                bytes<=0;nonzero<=0;mismatch<=0;
                if(first)locked<=1;
            end
        end
    end
    wire past,live,change_now,accept,complete,confirmed,open,current;
    wire [1:0] have;
    wire [4:0] a,b;
    wire lamp,writing,issued;
    wire [1:0] addr;
    wire [3:0] phase;
    wire [3:0] marks;
    // A physical demonstration command only uses the original grant path.
    // The manual release input exercises the receipt checker alone.
    wire demo=op==7;
    reg prior_lamp;
    always @(posedge clk or negedge run)begin
        if(!run)prior_lamp<=0;else prior_lamp<=lamp;
    end
    wire issue_edge=lamp && !prior_lamp;
    localparam TURN_BITS=WIDE?128:1;
    wire [TURN_BITS-1:0] ticket,echo;
    generate if(WIDE)begin: buffered
        assign ticket=shift;
        assign echo=shift;
    end else begin: serial_compare
        assign ticket=nonzero;
        assign echo=!mismatch;
    end endgenerate
    socket_reader #(.W(TURN_BITS)) checker_core(
        .clk(clk),.run(run),.restore(ui_in[0]),.owner_change(owner_change),
        .arm(first),.release_req((apply && ui_in[4]) || issue_edge),.cancel(stop),.offer(report),
        .target(target),.identity(identity),.source(source),.for_lamp(for_lamp),
        .challenge(ticket),.returned_turn(echo),
        .observed(uio_in[4:0]),.history_ok(uio_in[6]),.at_issue(uio_in[7]),
        .past(past),.live(live),.change_now(change_now),.accept(accept),
        .complete(complete),.confirmed(confirmed),.open(open),.have(have),.a(a),.b(b),.current(current));
    reg [3:0] event_bits;
    always @(posedge clk or negedge run)
        if(!run)event_bits<=0;
        else if(apply)event_bits<={past,live,change_now,accept};

    generate if(GRANT)begin: grant_demo
        // Each external issue/seal byte is represented by one volatile
        // erased/written bit. Only FF and 00 exist in this demonstration.
        reg [3:0] image;
        assign marks=image;
        wire [1:0] request=demo ? uio_in[2:1] : 2'd0;
        wire stop_ack,may_reopen;
        wire block=demo && uio_in[3];
        pecan controller(.clk(clk),.reset(!run),.blocked(block),.local_deny(stop),
            .local_issue(demo && uio_in[0]),.local_reopen(demo && uio_in[4]),
            .request(request),.issue1({8{!image[0]}}),.seal1({8{!image[1]}}),
            .issue2({8{!image[2]}}),.seal2({8{!image[3]}}),
            .nv_done(writing),.writing(writing),.addr(addr),.lamp(lamp),
            .stop_ack(stop_ack),.drive_ack(issued),.may_reopen(may_reopen),.phase(phase));
        always @(posedge clk or negedge run)
            if(!run)image<=0;else if(writing)image[addr]<=1;
    end else begin: no_lamp
        assign lamp=0;assign writing=0;assign addr=0;assign phase=0;assign marks=0;assign issued=0;
    end endgenerate
    reg [6:0] status;
    always @* begin
        case(op)
            4:status={have,a};
            5:status={have,b};
            6:status={fault,locked,bytes};
            7:status={writing,addr,marks};
            2:status={issued,writing,current,phase};
            3:status={open,complete,confirmed,event_bits};
            default:status={fault,current,open,complete,confirmed,have};
        endcase
    end
    assign uo_out={lamp,status};
    wire _unused=&{1'b0,ui_in[5:3],uio_in[5]};
endmodule
