// Independent history bits are observers only. No provenance bit is a
// control input. Watch any one successful wrap, with no bound on its time.
// Until then all writes count as old. Later writes must come from a new
// source or be copies of an existing entry. Reset preserves the stores.
module reuse_proof(
    input wire clk,reset_n,recycle,neutral,settled,at_limit,at_zero,
    input wire readable,erase_done,word_done,watch,duplicate,
    input wire [5:0] online,mask,input wire [154:0] new_frame,
    input wire [2:0] selected,
    output wire bad,witness
);
    wire [5:0] dirty,checked,erase;
    wire run,traffic,zero_gen,wrap_commit,fault;
    wire [2:0] state;
    wire [154:0] observed;
    clear_barrier control(.*);
    // Overapproximate memory traffic. Even malformed fresh writes and
    // arbitrary multicast to any subset may occur while the gate is open.
    wire [154:0] payload=duplicate?observed:new_frame;
    six_buffers store(.clk(clk),.traffic(traffic),.erase_done(erase_done),
        .erase(erase),.write_mask(mask),.word_in(payload),.read_index(selected),
        .dirty(dirty),.word_out(observed));
    reg crossed=0;
    reg [5:0] old=0;
    reg seen_old=0;
    wire prior=duplicate ? (selected<6 && old[selected]) : !crossed && (|new_frame);
    integer i;
    always @(posedge clk)begin
        if(wrap_commit && watch)crossed<=1;
        if(&old)seen_old<=1;
        for(i=0;i<6;i=i+1)begin
            if(erase_done && erase[i])old[i]<=0;
            else if(traffic && mask[i])old[i]<=prior;
        end
    end
    wire invalid_cut=wrap_commit && ((|dirty) || online!=63 || run ||
                   traffic || !readable || !at_limit || checked!=63 || !reset_n);
    // Inductive strengthening: an old record has nonzero physical bits.
    // At an all-zero barrier none can remain. An old origin cannot emerge
    // from a copying operation if there was no old source.
    assign bad=invalid_cut || (| (old & ~dirty)) || (crossed && (|old)) ||
               (!(|dirty) && (|observed)) || (traffic && (|erase));
    assign witness=seen_old && crossed && traffic && (|dirty);
endmodule

// Independent sequence check with arbitrary reports, stalls and resets.
// Each of the six actual erase strobes must complete in this fenced pass.
// Require every slot to have been observed clear after its own strobe.
module sweep_proof(
    input wire clk,reset_n,recycle,neutral,settled,at_limit,at_zero,
    input wire readable,erase_done,word_done,
    input wire [5:0] online,dirty,
    output wire bad
);
    wire run,traffic,zero_gen,wrap_commit,fault;
    wire [5:0] checked,erase;
    wire [2:0] state;
    clear_barrier control(.*);
    reg [5:0] last=0,read_back=0;
    always @(posedge clk)begin
        if(!reset_n || traffic)begin last<=0;read_back<=0;end
        else begin
            last<=erase_done?erase:6'b0;
            read_back<=read_back | (last & ~dirty & online & {6{readable}});
        end
    end
    assign bad=wrap_commit && (read_back!=63 || !word_done || traffic || (|dirty));
endmodule
