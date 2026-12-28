// Private wiring for a D9/E4/G1 slot. A synthesizable instance uses a
// constant LOCAL mask. Only the sweep fixture varies it, between trials.
// Neither a label match nor any value from the removable side can replace
// a hardwired position. Both sets of programming wires are one-way.
module local_row #(parameter integer W=7,parameter [W-1:0] LOCAL=7'h37,
                   parameter integer SWEEP=0)(
    input wire [W-1:0] trial_mask,inside_read,card_read,program_bit,
    input wire [7:0] card_label,input wire data_ready,
    output wire [W-1:0] reading,inside_set,card_set,output wire readable
);
    wire [W-1:0] home=SWEEP ? trial_mask:LOCAL;
    assign reading=(inside_read & home) | (card_read & ~home);
    assign inside_set=program_bit & home;
    assign card_set=program_bit & ~home;
    // A mismatched label is a reason to refuse, never proof of a card.
    assign readable=data_ready && ((&home) || card_label==8'hd9);
endmodule
