// One shared service clock. Independent rails feed a common fail-closed interlock.
// w and a are direct, durable readback values from two private byte cells.
// Each nonzero command requests one write. Until durable readback changes,
// a stalled command may repeat. A cut aborts all outstanding writes.
module pecan_mailbox(
    input wire clk, sender_up, pecan_up, grant, withdraw,
    input wire [7:0] w,a,
    input wire quiet, finished,
    output wire ready, reader_reset_n, issue, veto, pending, acknowledged,
    output wire [2:0] command
);
    localparam [2:0] PARK=0, READY=1, PREP=2, FIRST=3, RUN=4;
    localparam [2:0] NONE=0, RESERVE=1, SIGN=2, DROP=3, RETURN_ZERO=4;
    reg [2:0] state;
    reg ticket, sealed;
    wire up=sender_up && pecan_up;
    wire empty=w==0 && a==0;
    wire neutral=state==PARK && empty && !grant && !withdraw && quiet;
    wire keep_n=up && !withdraw;

    // Dedicated source latch. Async clear can only TAKE permission.
    // A stopped ticket cannot return until a new clean start.
    always @(posedge clk or negedge keep_n)
        if (!keep_n) ticket<=0;
        else if (neutral) ticket<=1;
        else if (state==PARK || (state==RUN && finished)) ticket<=0;

    assign ready=up && state==READY && empty && !withdraw && ticket;
    assign reader_reset_n=up && (state==FIRST || state==RUN);
    wire live=reader_reset_n && keep_n && ticket && w==8'hff && a==0;
    assign issue=live && state==FIRST;
    assign veto=!live;
    // PREP is still a reservation. It has no right to answer.
    assign pending=up && w!=0 && !live && (state!=PREP || !ticket);
    assign acknowledged=up && state==PARK && w!=0 && a==8'hff;

    always @(posedge clk or negedge up) begin
        if (!up) begin state<=PARK; sealed<=0; end
        else begin
            // Only PECAN observes the retired, silent reader. No host ACK pin.
            sealed<=state==PARK && quiet && w!=0 && a!=8'hff;
            case (state)
              PARK: if (neutral) state<=READY;
              READY: if (withdraw || !ticket || !empty) state<=PARK;
                     else if (grant) state<=PREP;
              PREP: if (a!=0) state<=PARK;
                    else if (w==8'hff) state<=(ticket && !withdraw)?FIRST:PARK;
              FIRST: state<=live?RUN:PARK;
              RUN: if (!live || finished) state<=PARK;
              default: state<=PARK;
            endcase
        end
    end

    // Durable four-phase return. Only the two endpoint patterns can open.
    // A partial ACK cannot release W. Nonzero W always means work on recovery.
    assign command= !up ? NONE :
       state==PREP && a==0 && w!=8'hff ? RESERVE :
       state!=PARK ? NONE :
       w!=0 && a==8'hff ? DROP :
       w!=0 && sealed && quiet ? SIGN :
       w==0 && a!=0 ? RETURN_ZERO : NONE;
endmodule
