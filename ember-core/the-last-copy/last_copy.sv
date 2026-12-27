// Normal inputs can create a frame only with the live source label or
// copy one already in the six buffers. There is no external tagged input.
// Debug pins and initial words are test instrumentation, never replay ports.
module last_copy #(parameter [15:0] INITIAL_GEN=0, INITIAL_SEAT=16'h1420)(
    input wire clk,reset_n,recycle,readable,erase_done,word_done,
    input wire [5:0] online,
    input wire [1:0] command,
    input wire end_now,send_new,copy_saved,deliver,
    input wire [116:0] symbols,
    input wire [5:0] destinations,
    input wire [2:0] selected,
    output wire [5:0] dirty,checked,erase,
    output wire [2:0] state,
    output wire [36:0] source_label,
    output wire ready,live,credit,ask,show_card,locked,in_flight,
    output wire traffic,wrap_commit,zero_gen,advance,seal,
    output reg [15:0] gen_nv,seat_nv
);
    initial begin gen_nv=INITIAL_GEN;seat_nv=INITIAL_SEAT;end
    wire [15:0] gen_data,seat_data,logical_word;
    wire [2:0] outer_phase;
    wire [3:0] inner_phase;
    wire run,fault,gate_lock,gate_ready,limit,g_live,g_credit,g_ask,g_show;
    wire [36:0] label;
    wire [154:0] data;
    reg [2:0] port;
    reg [3:0] pos;
    reg sending;
    wire neutral=command==0 && !send_new && !copy_saved && !deliver && !end_now;
    wire terminal=gen_nv==16'hffff && seat_nv[15:10]==6'd5 &&
                  seat_nv[9:5]!=31 && seat_nv[4:0]==0;
    wire zero=gen_nv==0 && seat_nv[15:10]==6'd5 && seat_nv[9:5]!=31 && seat_nv[4:0]==0;
    // gate_ready also excludes a pending display belonging to the last turn.
    clear_barrier control(.clk(clk),.reset_n(reset_n),.recycle(recycle),.neutral(neutral),
        .settled(gate_ready && !sending && !gate_lock && limit),
        .at_limit(terminal),.at_zero(zero),.readable(readable),.erase_done(erase_done),
        .word_done(word_done),.online(online),.dirty(dirty),.run(run),.traffic(traffic),
        .zero_gen(zero_gen),.wrap_commit(wrap_commit),.erase(erase),.fault(fault),
        .checked(checked),.state(state));
    assign locked=fault || gate_lock;
    assign ready=traffic && gate_ready && !sending;
    assign live=traffic && g_live;
    assign credit=traffic && g_credit;
    assign source_label=live?label:37'd0;
    assign ask=traffic && g_ask;
    assign show_card=traffic && g_show;
    assign in_flight=traffic && sending;
    wire capture=send_new && !copy_saved && live;
    wire duplicate=copy_saved && !send_new && data[154];
    wire [5:0] writes=(!sending && !deliver && (capture || duplicate))?destinations:0;
    six_buffers memory(.clk(clk),.traffic(traffic),.erase_done(erase_done),.erase(erase),
        .write_mask(writes),.word_in(capture?{1'b1,label,symbols}:data),
        .read_index(sending?port:selected),.dirty(dirty),.word_out(data));
    // No additional frame latch. While serializing, the selected slot
    // cannot change and the gate cannot enter a wrap.
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin sending<=0;pos<=0;port<=0;end
        else if(!traffic || !g_live || end_now)begin sending<=0;pos<=0;port<=0;end
        else if(!sending)begin
            if(deliver && data[154] && selected<6)begin sending<=1;port<=selected;pos<=0;end
        end else if(pos==13)begin sending<=0;pos<=0;port<=0;end
        else pos<=pos+1'b1;
    end
    wire [8:0] symbol=pos<13?data[pos*9+:9]:9'd0;
    rolling_turn gate(.clk(clk),.reset_n(run),.command(traffic?command:2'd0),
        .end_now(end_now),.readable(readable),.done(word_done),.fence(8'd0),
        .seat_nv(seat_nv),.gen_nv(gen_nv),.write_seat(seal),.write_gen(advance),
        .seat_data(seat_data),.gen_data(gen_data),.ready(gate_ready),.live(g_live),
        .credit(g_credit),.locked(gate_lock),.exhausted(limit),.ask(g_ask),
        .show_card(g_show),.source_label(label),.rx_label(data[153:117]),
        .valid(in_flight && pos<13),.halted(in_flight && pos==13),
        .trap(1'b0),.piece(symbol),.logical_word(logical_word),
        .phase(outer_phase),.inner_phase(inner_phase));
    always @(posedge clk)begin
        if(wrap_commit)gen_nv<=0;
        else if(traffic && word_done && advance)gen_nv<=gen_data;
        if(traffic && word_done && seal)seat_nv<=seat_data;
    end
endmodule
