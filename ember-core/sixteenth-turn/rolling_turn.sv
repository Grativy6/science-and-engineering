// Store one additional generation word per protected seat / amber route.
// The grant slot always has a closed (even) physical digit. XOR with 15
// reverses the 4-bit count. A full row ends where the next row starts.
module slot_map(
    input wire reverse,
    input wire [15:0] raw,
    output wire [15:0] mapped
);
    assign mapped={raw[15:5],raw[4:1]^{4{reverse}},raw[0]};
endmodule

module rolling_turn #(parameter E=16)(
    input wire clk,reset_n,
    input wire [1:0] command,
    input wire end_now,readable,done,
    input wire [7:0] fence,
    input wire [15:0] seat_nv,
    input wire [E-1:0] gen_nv,
    output wire write_seat,write_gen,
    output wire [15:0] seat_data,
    output wire [E-1:0] gen_data,
    output wire ready,live,credit,locked,exhausted,ask,show_card,
    output wire [E+20:0] source_label,
    input wire [E+20:0] rx_label,
    input wire valid,halted,trap,
    input wire [8:0] piece,
    output wire [15:0] logical_word,
    output reg [2:0] phase,
    output wire [3:0] inner_phase
);
    localparam RELEASE=0,WAITING=1,BUMP=2,VERIFY=3,LAUNCH=4,RUN=5,HOLD=6;
    reg [E-1:0] target;
    reg [15:0] snapshot;
    reg [7:0] owner;
    reg [1:0] decision;
    wire g_write,g_credit,g_live,g_ready,g_ask,g_show,g_locked;
    wire [15:0] logical_write;
    wire [20:0] low;
    slot_map decode(gen_nv[0],seat_nv,logical_word);
    slot_map encode(gen_nv[0],logical_write,seat_data);
    wire full=logical_word[4:0]==30;
    assign exhausted=full && (&gen_nv);
    wire cancel=end_now || trap;
    wire same_reader=readable && !fence[0] && fence==owner;
    wire stable=same_reader && gen_nv==target;
    wire boundary=same_reader && seat_nv==snapshot && full &&
                  !(&gen_nv) && gen_nv+1'b1==target;
    wire running=reset_n && phase==RUN && stable && !g_locked && !cancel;
    assign ready=reset_n && phase==WAITING && g_ready && !cancel;
    assign locked=reset_n && (phase==HOLD || g_locked);
    assign live=running && g_live;
    assign credit=running && g_credit;
    assign show_card=running && g_show;
    assign ask=running && g_ask;
    assign write_gen=reset_n && phase==BUMP && boundary && !cancel;
    assign gen_data=target;
    assign write_seat=running && g_write;
    // The full label is stamped by the trusted source before delay. A relay
    // cannot take an old low tag and stamp it with the current high bits.
    assign source_label=live?{target,low}:0;
    wire fresh=running && rx_label[E+20:21]==target;
    wire [1:0] start_cmd=phase==LAUNCH && stable && seat_nv==snapshot && !cancel?
                         decision:2'd0;
    turn_guard inner(
        .clk(clk),.reset_n(reset_n),.command(start_cmd),
        .end_now(end_now || (phase==RUN && !stable)),
        .readable(readable),.done(done && write_seat),.fence(fence),
        .journal(logical_word),.write_nv(g_write),.write_data(logical_write),
        .ready(g_ready),.live(g_live),.credit(g_credit),.locked(g_locked),
        .ask(g_ask),.show_card(g_show),.source_label(low),.phase(inner_phase),
        .rx_label(rx_label[20:0]),.valid(fresh && valid),
        .halted(fresh && halted),.trap(trap),.piece(piece));

    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin
            phase<=RELEASE;target<=0;owner<=0;snapshot<=0;decision<=0;
        end else if(g_locked)phase<=HOLD;
        else case(phase)
            RELEASE:if(command==0 && !cancel && !valid && !halted && g_ready)
                phase<=WAITING;
            WAITING:if(command!=0)begin
                if(!ready || command==3 || (command==2 && exhausted))phase<=RELEASE;
                else begin
                    owner<=fence;snapshot<=seat_nv;decision<=command;
                    if(command==2 && full)begin
                        target<=gen_nv+1'b1;phase<=BUMP;
                    end else begin target<=gen_nv;phase<=LAUNCH;end
                end
            end
            BUMP:if(!boundary)phase<=HOLD;
                 else if(cancel)phase<=RELEASE;
                 else if(done)phase<=VERIFY;
            VERIFY:if(!stable || seat_nv!=snapshot || logical_word[4:0]!=0)phase<=HOLD;
                   else phase<=cancel?RELEASE:LAUNCH;
            LAUNCH:if(!stable || seat_nv!=snapshot)phase<=HOLD;
                   else if(cancel)phase<=RELEASE;
                   else if(g_ready)phase<=RUN;
            RUN:if(!stable)phase<=HOLD;
                else if(cancel || g_ready)phase<=RELEASE;
            default:phase<=HOLD;
        endcase
    end
endmodule
