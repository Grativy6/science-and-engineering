// One reset, 128 boot comparisons and two six-edge turns. Each input
// can change at every edge. The two datapath fault detectors are abstract.
module check(input wire clk, owner_manifest_bit, slot_current, owner_grant, stop,
             input wire [1:0] private_cue,input wire stall, kill,
             input wire [15:0] instruction,input wire math_bad,addr_bad,
             output wire bad);
    reg [7:0] k=0;
    always @(posedge clk)k<=k+1;
    wire reset_n=k!=0;
    wire [31:0] load_data=0,store_data,accumulator;
    wire [8:0] address;
    wire [7:0] pc;
    wire write_en,halted,trap,report,review,spend;
    wire running_probe,open_probe,capture_probe,issue_probe,retire_probe,request_probe,fault_probe;
    ember_pecan dut(.*);
    localparam [127:0] KEY=128'h504543414e2d454d4245522d31e13124;
    wire boot=k>0 && k<=128;
    wire head=KEY[128-k];
    reg mismatch,stopped,faulted,flight,event_seen;
    reg arm,candidate,routed,approved,committed;
    wire opened=k==129||k==135;
    wire deadline=k==130||k==136;
    wire delivery=k==131||k==137;
    wire readout=k==132||k==138;
    wire decision=k==133||k==139;
    wire answer=k==134||k==140;
    wire working=k>=129 && !mismatch;
    wire live=working && !stopped;
    wire exact=instruction==16'h9000;
    wire [3:0] code=instruction[15:12];
    wire reserve=opened && live && exact && !(kill||stall);
    wire finish=deadline && live && flight && !(kill||stall);
    wire legacy=live && !flight && !exact && !stall && !kill;
    wire invalid=code>8 || ((code==2||code==3) && addr_bad) ||
                 ((code==6||code==7||code==8) && math_bad);
    wire err=live && (kill || (flight && !finish) ||
        (!flight && exact && !reserve) || (legacy && invalid));
    wire valid=working && slot_current && !stop && !kill && !faulted && !err;
    wire before_grant=valid && !owner_grant;
    always @(posedge clk)begin
        if(!reset_n)begin
            mismatch<=0;stopped<=0;faulted<=0;flight<=0;event_seen<=0;
            arm<=0;candidate<=0;routed<=0;approved<=0;committed<=0;
        end else begin
            if(boot && head!=owner_manifest_bit)mismatch<=1;
            if(err)faulted<=1;
            if(err || (legacy && code==0))stopped<=1;
            flight<=reserve;
            event_seen<=finish;
            if(opened)arm<=before_grant;
            if(deadline)candidate<=arm && finish && before_grant && private_cue==1;
            if(delivery)routed<=candidate && before_grant;
            if(readout)approved<=routed && valid && owner_grant;
            if(decision)committed<=approved && valid && owner_grant;
        end
    end
    wire permit=decision && approved && valid && owner_grant;
    wire r=readout && routed;
    assign bad=reset_n && (
        {running_probe,open_probe,capture_probe}!={working,working&&opened,working&&deadline} ||
        {issue_probe,retire_probe,request_probe}!={reserve,finish,event_seen} ||
        {fault_probe,trap,halted}!={err,faulted,stopped} ||
        write_en!=(legacy&&code==3&&!addr_bad) ||
        {review,spend,report}!={r,permit,(boot?head:(r||(answer&&committed)))});
endmodule
