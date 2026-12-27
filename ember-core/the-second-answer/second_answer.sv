// All inputs are inside the trust boundary except propose and question.
// Only visible, held and word cross it on the way out. In particular neither
// Library pulse nor ROM addresses are output pins for the household.
module second_answer(
    input wire clk, reset_n, stop,
    input wire propose, input wire [2:0] question,
    input wire confirm, input wire [2:0] approved_question,
    input wire [7:0] peaches, input wire [2:0] capacity,
    input wire [5:0] permitted, input wire share_capacity, same_snapshot,
    input wire [12:0] saved, input wire write_done,
    output wire write_enable, output wire [12:0] save_id,
    output wire [14:0] header_address, input wire [15:0] start_key, end_key,
    input wire [12:0] refusal,
    output wire [15:0] pair_address, input wire [15:0] key,
    input wire [12:0] target,
    output wire visible, held, output wire [15:0] word
);
    localparam [3:0] DRAIN=0, IDLE=1, REVIEW=2, BACK=3, COMMIT=4,
                     CAPTURE=5, SEARCH=6, WRITE=7, VERIFY=8, FAULT=9;
    localparam [12:0] LAST=4117;
    reg [3:0] phase, count;
    reg [2:0] q, original_capacity;
    reg [7:0] original_count;
    reg [12:0] original_id, dest;
    reg [15:0] raw, lo, hi;
    reg found, strobe, hidden;
    reg [15:0] payload;
    wire awake=reset_n && !stop;
    wire provisioned=same_snapshot && saved!=0 && saved<=LAST && capacity!=0;

    // A frozen snapshot with the same typed roles and units as The Lending Library.
    // For this study the owner may disable each of the six inputs independently.
    function automatic [15:0] record(input [9:0] value, input [5:0] mask, input permit);
        record={permit ? mask : 6'b0, value+10'd1};
    endfunction
    wire [159:0] bank={64'd0,
        record(125,6'h08,permitted[5]),record(40,6'h0c,permitted[4]),
        record(150,6'h0c,permitted[3]),record(2,6'h0a,permitted[2]),
        record({2'b0,peaches},6'h0f,permitted[1]),
        record({7'b0,capacity},6'h0f,permitted[0])};
    function automatic [2:0] job(input [2:0] route);
        job=route<=3 ? 3'd0 : route-3'd3;
    endfunction
    wire [2:0] tool=job(q);
    wire access_ok;
    library_policy recheck(bank,tool,,,access_ok);
    // Q0 is a separate owner-approved statement of capacity. Permission to
    // compute a plan never authorizes that statement on its own.
    wire allowed=q==0 ? share_capacity && permitted[0] : access_ok;
    wire still_valid=provisioned && allowed && peaches==original_count &&
         capacity==original_capacity && (phase==VERIFY || original_id==saved);
    wire lready;
    wire start=phase==IDLE && lready && provisioned && propose && !confirm && question<7;
    wire approve=phase==REVIEW && confirm && approved_question==q && still_valid;
    wire [5:0] pulses;
    wire [239:0] results;
    wire abandon=(phase>=REVIEW && phase<=VERIFY && !still_valid) ||
                 (phase==REVIEW && confirm && approved_question!=q);
    librarian previous(
        .clk(clk),.reset_n(reset_n),.stop(stop || abandon),
        .request(start && question!=0),.requested_tool(job(question)),
        .panel(approve && q!=0 ? 3'd1 : 3'd0),.confirmed_tool(tool),
        .id(4'b0),.value(10'b0),.rights(6'b0),.verified_capacity(capacity),
        .records(bank),.nv_done(1'b0),.ready(lready),.pulse(pulses),.ports(results),
        .write_nv(),.address(),.data(),.pending(),.named_tool(),.held(),.phase());
    wire [39:0] answer=results[40*tool+:40];
    wire [15:0] compact_pair={answer[27:20],answer[7:0]};
    wire [15:0] candidate=q==0 ? {13'b0,capacity} :
        q==2 || q==5 ? answer[35:20] : q==3 ? answer[15:0] : compact_pair;

    // Trusted ROM. Binary search pads to nine probes even for a hit on probe one.
    assign header_address=phase==CAPTURE ?
        ({2'd0,original_id}-15'd1)*15'd7+{12'd0,q} : 15'd0;
    wire [15:0] middle=lo+((hi-lo)>>1);
    wire probe=phase==SEARCH && lo<hi && !found;
    assign pair_address=probe ? middle : 16'd0;
    assign write_enable=awake && phase==WRITE && still_valid && dest!=0 && dest<=LAST;
    assign save_id=write_enable ? dest : 13'd0;
    assign visible=awake && strobe;
    assign held=visible && hidden;
    assign word=visible && !hidden ? payload : 16'd0;

    always @(posedge clk or negedge awake)begin
        if(!awake)begin
            phase<=DRAIN; strobe<=0; hidden<=0; payload<=0;
            original_id<=0; original_count<=0; original_capacity<=0; q<=0;
            lo<=0; hi<=0; raw<=0; count<=0; found<=0; dest<=0;
        end else begin
            strobe<=0; hidden<=0; payload<=0;
            if(abandon)phase<=DRAIN;
            else case(phase)
              DRAIN:if(!propose && !confirm && provisioned)phase<=IDLE;
              IDLE:begin
                if(start)begin
                    q<=question; original_id<=saved;
                    original_count<=peaches; original_capacity<=capacity;
                    phase<=REVIEW;
                end else if(propose || confirm || !provisioned)phase<=DRAIN;
              end
              REVIEW:if(approve)phase<=BACK;
              BACK:phase<=COMMIT;
              COMMIT:phase<=CAPTURE;
              CAPTURE:begin
                if(q!=0 && pulses!=(6'd1<<tool))phase<=FAULT;
                else begin
                    raw<=candidate; lo<=start_key; hi<=end_key; dest<=refusal;
                    found<=0; count<=0; phase<=SEARCH;
                end
              end
              SEARCH:begin
                if(probe)begin
                    if(key==raw)begin dest<=target; found<=1; end
                    else if(key<raw)lo<=middle+16'd1;
                    else hi<=middle;
                end
                count<=count+4'd1;
                if(count==8)phase<=WRITE;
              end
              WRITE:begin
                if(!write_enable)phase<=FAULT;
                else if(write_done)phase<=VERIFY;
              end
              VERIFY:begin
                if(saved!=dest)phase<=FAULT;
                else begin
                    strobe<=1; hidden<=!found; payload<=found ? raw : 16'd0;
                    phase<=DRAIN;
                end
              end
              default:phase<=FAULT;
            endcase
        end
    end
endmodule
