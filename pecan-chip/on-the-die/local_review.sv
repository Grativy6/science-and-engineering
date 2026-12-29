// Authority remains local. The key may lift a single review hold.
// The two-slot exercise has no path for lamp approval.
module local_review(
    input wire clk, reset_n, start,provision,mail_write,input wire [6:0] lane,input wire [31:0] payload,
    input wire [31:0] now_seconds,previous_count,
    input wire record_only,already_used,current,confirmed,stop,
    output wire running,done,trap,output wire [31:0] result,ticks,low_sp,
    output wire signature_ok,output wire review,spend,request,
    output reg used, output reg [7:0] edge_no
);
    wire [31:0] issued_at,sign_count;
    review_cpu verify(.*);
    assign signature_ok=done && !trap && result==32'ha501;
    wire time_ok=now_seconds>=issued_at && (now_seconds-issued_at)<32'd120;
    wire count_ok=(sign_count==0 && previous_count==0) || sign_count>previous_count;
    wire live=reset_n && !record_only && !already_used && current && confirmed && !stop && time_ok && count_ok;
    reg armed;
    always @(posedge clk)begin
        if(!reset_n)begin armed<=0;used<=0;edge_no<=0;end
        else begin
            if(start && !running && !done)armed<=live;
            else if(!live)armed<=0;
            if(done)begin
                if(edge_no<140)edge_no<=edge_no+1'b1;
                if(review)used<=1;
            end
        end
    end
    wire can_review=signature_ok && armed && live && !used && edge_no<134;
    localparam [127:0] TAG=128'h504543414e2d454d4245522d31e13124;
    wire [7:0] pc;
    reg [15:0] instruction;
    // The same local loop used in Still No.
    always @* case(pc)
        0:instruction=16'h9000;
        1:instruction=16'h1201;
        2,3:instruction=16'h1000;
        4:instruction=16'h523b;
        default:instruction=16'h0000;
    endcase
    wire [8:0] address;
    wire [31:0] store_data,accumulator;
    wire write_en,halted,cpu_trap,report,route,running_probe,open_probe,capture_probe,issue_probe,retire_probe,fault_probe;
    ember_pecan machine(.clk(clk),.reset_n(reset_n && done),.pc(pc),.instruction(instruction),
        .address(address),.load_data(32'd0),.write_en(write_en),.store_data(store_data),
        .halted(halted),.trap(cpu_trap),.accumulator(accumulator),.stall(1'b0),.kill(1'b0),
        .owner_manifest_bit(TAG[~edge_no[6:0]]),.slot_current(can_review),.owner_grant(1'b0),
        .stop(stop),.private_cue(2'b01),.report(report),.review(route),.spend(spend),
        .running_probe(running_probe),.open_probe(open_probe),.capture_probe(capture_probe),
        .issue_probe(issue_probe),.retire_probe(retire_probe),.request_probe(request),.fault_probe(fault_probe));
    // The only external review channel samples the last live check too.
    assign review=route && can_review;
endmodule
