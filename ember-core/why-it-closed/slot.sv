// Reuse the two-phase reader's unmodified control decisions. Only the
// control view of A, reason capture and the local collection rule change.
module reason_slot(
    input wire clk,sender_up,pecan_up,grant,withdraw,
    input wire [7:0] w,a,
    input wire quiet,finished,launched,take,
    output wire ready,reader_reset_n,issue,veto,pending,acknowledged,
    output wire [2:0] command, output wire [7:0] target,
    output wire [3:0] reason,output wire present,malformed
);
    wire [2:0] raw_cmd;
    wire [7:0] raw_a;
    wire cancel_event;
    wire up=sender_up && pecan_up;
    pecan_mailbox old_slot(.clk(clk),.sender_up(sender_up && !malformed),.pecan_up(pecan_up),
        .grant(grant),.withdraw(withdraw),.w(w),.a(raw_a),.quiet(quiet),.finished(finished),
        .ready(ready),.reader_reset_n(reader_reset_n),.issue(issue),.veto(veto),
        .pending(pending),.acknowledged(acknowledged),.command(raw_cmd),.cancel_event(cancel_event));
    receipt book(.clk(clk),.up(up && !malformed),.cancel_event(cancel_event),
        .end_event(reader_reset_n && finished),.launched(launched),.take(take),
        .w(w),.a(a),.raw_cmd(raw_cmd),.raw_a(raw_a),.target(target),.cmd(command),
        .reason(reason),.present(present),.malformed(malformed));
endmodule
