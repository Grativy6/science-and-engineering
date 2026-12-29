// Simulation connection of Ember Core and PECAN. The *probe outputs
// are observation points inside the trust boundary, never caller inputs.
module ember_pecan #(
    parameter [7:0] IMAGE=8'h24
)(
    input wire clk, reset_n,
    output wire [7:0] pc, input wire [15:0] instruction,
    output wire [8:0] address, input wire [31:0] load_data,
    output wire write_en, output wire [31:0] store_data,
    output wire halted,trap,output wire [31:0] accumulator,
    input wire stall,kill,
    input wire owner_manifest_bit,slot_current,owner_grant,stop,
    input wire [1:0] private_cue,output wire report,review,spend,
    output wire running_probe,open_probe,capture_probe,issue_probe,
    output wire retire_probe,request_probe,fault_probe
);
    ember_offer_core cpu(.running(running_probe),.at_open(open_probe),
        .at_capture(capture_probe),.issued(issue_probe),.retire_offer(retire_probe),
        .fault_now(fault_probe),.*);
    retirement_gate #(.IMAGE(IMAGE)) pecan(
        .clk(clk),.rst_n(reset_n),.retire_offer(retire_probe),
        .running(running_probe),.at_open(open_probe),.at_capture(capture_probe),
        .request_q(request_probe),.stop(stop || kill || trap || fault_probe),.*);
endmodule
