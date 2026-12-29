// A window is 16 four-bit digits, most significant first.
// For each output use the cyclic row 1 0 2 0 1 1 0 1 0 9 1 0 1 2 D 1.
// One digit rotates for the second output. Half twice multiplies by D.
module fold_byte(input wire [63:0] window, output wire [7:0] check_byte);
    function automatic [3:0] twice(input [3:0] a);
        twice={a[2:0],1'b0} ^ (a[3] ? 4'h3 : 4'h0);
    endfunction
    function automatic [3:0] half(input [3:0] a);
        half={1'b0,a[3:1]} ^ (a[0] ? 4'h9 : 4'h0);
    endfunction
    function automatic [3:0] mix(input [63:0] w);
        mix=w[63:60] ^ w[47:44] ^ w[43:40] ^ w[35:32] ^
            w[23:20] ^ w[15:12] ^ w[3:0] ^
            twice(w[55:52] ^ w[11:8]) ^
            half(w[27:24] ^ half(w[7:4]));
    endfunction
    assign check_byte=~{mix(window),mix({window[59:0],window[63:60]})};
endmodule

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

// Room for Ember. One fixed, synthetic four-entry resident, no loader.
// D9, E1, 31 and the action table are public literals, not credentials.
// UI is a fixture for independent local wires. Keep the private panel
// physically separate from any draft transport in a real implementation.
module ember_tile #(
    parameter [7:0] DEVICE=8'hd9, RESIDENT=8'he1, REVISION=8'h31,
    parameter [7:0] IMAGE=8'h24
)(
    input wire [7:0] ui_in, output wire [7:0] uo_out,
    input wire [7:0] uio_in, output wire [7:0] uio_out, uio_oe,
    input wire boot_shift,boot_copy, input wire [7:0] boot_byte, output wire [63:0] boot_window,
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
    assign boot_window=shift[127:64];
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
        // The first eight reads stage u twice. During the next eight, the top
        // window rotates through u while new check bytes enter at the bottom.
        // The unchanged output pass shifts in zeros, clearing all 128 places.
        if(boot_shift)shift<={shift[119:64],boot_copy ? boot_byte : shift[63:56],
                              shift[55:0],boot_byte};
        else if(run && data && !stop)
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

// Read a sealed on-die row before releasing Ember. The macro has no
// program path on the user pins. All reads happen with Ember in reset.
// Address 0 is the most significant ID bit. Addresses 128..135 contain
// the number of zero bits, least significant bit first. Read eight seal
// cells last. On success, emit the recoded snapshot before reuse.
module otp_boot(
    input wire clk,ena,rst_n,scan,bit_in,
    input wire [63:0] window,
    output wire [7:0] addr,load_byte,readback,
    output wire shift,ready
);
    reg [7:0] step,zeros;
    reg [6:0] partial;
    reg failed;
    wire active=ena && !rst_n && scan;
    wire payload=!step[7];
    wire check=step[7:3]==5'd16;
    wire seal=step[7:3]==5'd17;
    wire emit=step>=144 && step<176 && !failed;
    wire odd=step[0];
    wire last_bit=&step[2:0];
    wire reserved=step==128 && zeros[6:0]==0;
    assign addr=step;
    assign ready=step==176 && !failed;
    assign shift=active && ((payload && last_bit) || (emit && odd));
    wire [7:0] front=window[63:56];
    wire [7:0] next_byte={partial,bit_in};
    wire [7:0] encoded;
    fold_byte formatter(window,encoded);
    assign load_byte=payload ? (step[6] ? encoded : next_byte) : 8'b0;
    assign readback={1'b0,failed,ready,emit,emit ? (odd ? front[3:0] : front[7:4]) : 4'b0};
    always @(posedge clk)begin
        if(!ena || (!rst_n && !scan))begin
            step<=0;zeros<=0;failed<=0;
        end else if(!rst_n)begin
            if(step<176)step<=step+1'b1;
            if(payload)begin
                // This is the folded-name profile only. Verify the entire
                // original row before allowing any digit onto the link.
                // The first 64 cells have even width. Zero and one counts share parity.
                if(step==64 && zeros[0])failed<=1;
                if(step[6] && last_bit && next_byte!=~front)failed<=1;
                partial<={partial[5:0],bit_in};
                if(!bit_in)zeros<=zeros+1'b1;
            end
            if(check)begin
                if(reserved || zeros[0]!=bit_in)failed<=1;
                zeros<={1'b0,zeros[7:1]};
            end
            if(seal && !bit_in)failed<=1;
        end else if(!ready)failed<=1;
    end
endmodule

module tt_um_pecan_wafer(
    input wire [7:0] ui_in,output wire [7:0] uo_out,
    input wire [7:0] uio_in,output wire [7:0] uio_out,uio_oe,
    input wire ena,clk,rst_n
);
    wire [7:0] address,load_byte,status,response;
    wire [63:0] window;
    wire bit_in,shift,ready;
    // Opaque on-die memory boundary. No identity parameter in the netlist.
    otp144 row(.a0(address[0]),.a1(address[1]),.a2(address[2]),.a3(address[3]),
        .a4(address[4]),.a5(address[5]),.a6(address[6]),.a7(address[7]),.q(bit_in));
    otp_boot boot(clk,ena,rst_n,ui_in[7],bit_in,window,address,load_byte,status,shift,ready);
    wire live=ena && ready;
    ember_tile unit(.ena(live),.uo_out(response),.boot_shift(shift),
        .boot_byte(load_byte),.boot_window(window),.boot_copy(address<64),.*);
    assign uo_out=!ena ? 8'b0 : !rst_n ? (ui_in[7] ? status : response) :
                  ready ? response : 8'h40;
endmodule
