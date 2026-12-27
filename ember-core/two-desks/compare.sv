// All 173 outside inputs vary independently on every clock in each world.
// The panel, protected local writer pins, local stop, power and clock are
// common. The review outputs may intentionally differ.
module compare(
    input wire clk,reset_n,stop,input wire [1:0] panel,
    input wire l_valid,l_halt,l_fault,input wire [8:0] l_piece,
    input wire [172:0] a,b,
    output wire different
);
    reg boot=0;
    always @(posedge clk)boot<=1;
    wire [25:0] state_a,state_b;
    wire [NUMREGS-1:0] regs_a,regs_b;
    two_desks desk_a(.clk(clk),.reset_n(boot && reset_n),.stop(stop),.panel(panel),
        .l_valid(l_valid),.l_halt(l_halt),.l_fault(l_fault),.l_piece(l_piece),
        .mb_packet(a[154:0]),.mb_put(a[155]),.mb_discard(a[156]),
        .mb_ack(a[157]),.mb_read(a[158]),.inspect(a[159]),.clear(a[160]),
        .r_valid(a[161]),.r_halt(a[162]),.r_fault(a[163]),.r_piece(a[172:164]),
        .ready(state_a[0]),.execute(state_a[1]),.credit(state_a[2]),
        .ask(state_a[3]),.spend(state_a[4]),.display(state_a[5]),.locked(state_a[6]),
        .seat(state_a[22:7]),.phase(state_a[25:23]),.observed_q(regs_a),
        .reading(),.pending(),.view_open(),.suggests_question(),.notice(),.frozen());
    two_desks desk_b(.clk(clk),.reset_n(boot && reset_n),.stop(stop),.panel(panel),
        .l_valid(l_valid),.l_halt(l_halt),.l_fault(l_fault),.l_piece(l_piece),
        .mb_packet(b[154:0]),.mb_put(b[155]),.mb_discard(b[156]),
        .mb_ack(b[157]),.mb_read(b[158]),.inspect(b[159]),.clear(b[160]),
        .r_valid(b[161]),.r_halt(b[162]),.r_fault(b[163]),.r_piece(b[172:164]),
        .ready(state_b[0]),.execute(state_b[1]),.credit(state_b[2]),
        .ask(state_b[3]),.spend(state_b[4]),.display(state_b[5]),.locked(state_b[6]),
        .seat(state_b[22:7]),.phase(state_b[25:23]),.observed_q(regs_b),
        .reading(),.pending(),.view_open(),.suggests_question(),.notice(),.frozen());
    assign different=boot && ({state_a,regs_a}!={state_b,regs_b});
endmodule
