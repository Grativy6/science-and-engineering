// Two Desks. Same model, separate live contexts. The board can replace
// its draft at any time. Only a full, canonical snapshot starts a read.
module mail_format(input wire [154:0] text,output wire ok);
    wire [4:0] length=text[148:144];
    wire [15:0] bad;
    genvar j;
    generate for(j=0;j<16;j=j+1)begin: symbols
        wire [8:0] id=text[9*j+:9];
        assign bad[j]=j<length ? id==0 || id>=480 : id!=0;
    end endgenerate
    assign ok=text[154:149]==0 && length>0 && length<=16 && !(|bad);
endmodule

// The preview is a private status classification. It is neither a
// question display nor a source of local control or prompt tokens.
module reading_desk(
    input wire clk,reset_n,read_mail,replace_mail,have_mail,inspect,clear,
    input wire [154:0] inbox,
    input wire r_valid,r_halt,r_fault,
    input wire [8:0] r_piece,
    output reg [154:0] frozen,
    output reg reading,pending,view_open,
    output wire suggests_question
);
    wire format_ok;
    mail_format format(inbox,format_ok);
    reg result,can_inspect;
    wire start=reset_n && !reading && !pending && read_mail && have_mail &&
               !clear && !replace_mail && format_ok && !r_halt && !r_fault && !r_valid;
    wire proposal;
    question_frame match_frame(.clk(clk),.reset_n(reset_n && !clear),.begin_frame(start),
        .valid(r_valid && reading),.halted(r_halt && reading),.trap(r_fault),
        .piece(r_piece),.active(),.proposal(proposal));
    assign suggests_question=reset_n && view_open && pending && result;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin
            reading<=0;pending<=0;view_open<=0;result<=0;frozen<=0;can_inspect<=0;
        end else if(clear)begin
            reading<=0;pending<=0;view_open<=0;result<=0;frozen<=0;can_inspect<=0;
        end else if(start)begin
            frozen<=inbox;reading<=1;
        end else if(reading && r_fault)begin
            reading<=0;result<=0;frozen<=0;
        end else if(reading && r_halt)begin
            reading<=0;pending<=1;result<=proposal;can_inspect<=0;
        end else if(pending)begin
            if(!inspect)can_inspect<=1;
            else if(can_inspect)view_open<=1;
        end
    end
endmodule

// The authorized side has no 'accept current draft' operation. A new
// human decision names a locally defined turn. The reader cannot issue it.
module two_desks(
    input wire clk,reset_n,stop,
    input wire [1:0] panel,
    input wire mb_put,mb_discard,mb_ack,mb_read,
    input wire [154:0] mb_packet,
    input wire inspect,clear,
    input wire r_valid,r_halt,r_fault,input wire [8:0] r_piece,
    input wire l_valid,l_halt,l_fault,input wire [8:0] l_piece,
    output wire ready,execute,credit,ask,spend,display,locked,
    output wire [15:0] seat,output wire [2:0] phase,
    output wire reading,pending,view_open,suggests_question,notice,
    output wire [154:0] frozen
);
    wire [154:0] draft;
    wire present;
    messenger protected_side(.clk(clk),.reset_n(reset_n),.stop(stop),.panel(panel),
       .local_valid(l_valid),.local_halt(l_halt),.local_fault(l_fault),.local_piece(l_piece),
       .mb_put(mb_put),.mb_discard(mb_discard),.mb_ack(mb_ack),.mb_packet(mb_packet),
       .draft(draft),.present(present),.notice(notice),.ready(ready),.execute(execute),
       .credit(credit),.ask(ask),.spend(spend),.display(display),.locked(locked),
       .seat(seat),.phase(phase));
    reading_desk reader(.clk(clk),.reset_n(reset_n),.read_mail(mb_read),
        .replace_mail(mb_put || mb_discard),.have_mail(present),.inbox(draft),
        .inspect(inspect),.clear(clear),.r_valid(r_valid),.r_halt(r_halt),
        .r_fault(r_fault),.r_piece(r_piece),.reading(reading),.pending(pending),
        .view_open(view_open),.suggests_question(suggests_question),.frozen(frozen));
endmodule
