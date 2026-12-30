// The two memories keep their original separation. The panel sees only
// bytes from the RV32 ROM and never takes a motherboard text string.
module before_tap(
    input wire clk,reset_n,seal,provision,mail_write,input wire [6:0] lane,input wire [31:0] payload,
    input wire [31:0] now_seconds,previous_count,
    input wire current,already_used,record_only,stop,
    input wire panel_present,refresh,button,sense_valid,sense_pixel,
    output wire pixel,scan,last_pixel,waiting,armed,key_ready,allowed,failed,
    output wire [255:0] key_challenge,
    output wire running,done,trap,output wire [31:0] result,ticks,low_sp,
    output wire signature_ok,review,spend,request,
    output reg used,output reg [7:0] edge_no
);
    reg [6:0] words,rx;
    reg frozen,opened;
    wire [31:0] issued_at,sign_count;
    wire paused,char_out,hash_out,seal_out,fill,ready,bad;
    wire [7:0] tx_byte;
    wire [255:0] prepared;
    wire load_ok=provision && !frozen && !seal && !mail_write && words<79 && lane==words;
    wire start=seal && !frozen && words==79 && !mail_write && !provision;
    wire receive=mail_write && opened && !seal && !provision && rx<80 && lane==rx;
    wire bad_write=(provision && !load_ok) || (seal && !start) || (mail_write && !receive);
    wire live=current && !record_only && !already_used && now_seconds>=issued_at &&
              now_seconds-issued_at<120 && issued_at<=32'hffffff87;
    wire count_ok=(sign_count==0 && previous_count==0) || sign_count>previous_count;
    wire accept_data=receive && key_ready;
    wire resume_key=accept_data && rx==79;
    always @(posedge clk)begin
        if(!reset_n)begin words<=0;rx<=0;frozen<=0;opened<=0;end
        else begin
            if(load_ok)words<=words+1'b1;
            if(start)frozen<=1;
            if(key_ready)opened<=1;
            if(accept_data)rx<=rx+1'b1;
        end
    end
    display_cpu cpu(.provision(load_ok),.mail_write(accept_data),.*);
    screen oled(.challenge(prepared),.frame_ready(ready),.*);
    consent owner(.clk(clk),.reset_n(reset_n),.begin_card(start),.ready(ready),.last_pixel(last_pixel),
        .unhealthy(bad||bad_write||trap|| (done && result!=32'ha501)),.valid(live),
        .present(panel_present),.refresh(refresh),.button(button),.cancel(stop),
        .response_done(receive && rx==79),.fill(fill),.scan(scan),.waiting(waiting),.armed(armed),
        .release_key(key_ready),.allowed(allowed),.failed(failed));
    assign key_challenge=key_ready ? prepared : 256'd0;
    assign signature_ok=done && !trap && result==32'ha501;
    wire can_review=signature_ok && allowed && count_ok && !used && edge_no<134;
    always @(posedge clk)begin
        if(!reset_n)begin used<=0;edge_no<=0;end
        else if(done)begin
            if(edge_no<140)edge_no<=edge_no+1'b1;
            if(review)used<=1;
        end
    end
    localparam [127:0] TAG=128'h504543414e2d454d4245522d31e13124;
    wire [7:0] pc;
    reg [15:0] instruction;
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
    assign review=route && can_review;
endmodule
