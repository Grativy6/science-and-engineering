// Private two-lab catalog adapter. ROM ports, format latch, owner pins and IDs
// are protected. One reader owns the atomic word. Only visible/held/word reach
// the recipient. A fresh reset performs a fixed 16-cycle lookup after load.
module reader24(
    input wire clk,reset_n,load,stop,bound,
    input wire request,input wire [3:0] code,
    input wire confirm,input wire [3:0] owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,
    input wire source_quiet,source_bound,
    input wire [23:0] offer,saved,input wire write_done,
    output wire [13:0] head_addr,input wire [55:0] header,
    output wire [17:0] slot_addr,input wire [31:0] slot,
    output wire [14:0] shape_addr,input wire [119:0] shape,
    output wire ready,old_enabled,write_enable,output wire [23:0] new_word,
    output wire [7:0] private_count,output wire [2:0] private_capacity,
    output wire visible,held,output wire [15:0] word
);
    localparam [2:0] OFF=0, SEARCH=1, SLOT=2, SHAPE=3, RUN=4;
    localparam [23:0] LAST=24'd15907911;
    reg [2:0] phase;
    reg [13:0] lo,hi;
    reg [3:0] count;
    reg [23:0] lookup_id,first_id;
    reg [55:0] chosen;
    reg [25:0] descriptor;
    reg [112:0] normalized;
    wire [23:0] key=saved!=0 ? saved : offer;
    wire [13:0] middle=lo+((hi-lo)>>1);
    assign head_addr=phase==SEARCH && lo<hi ? middle : 0;
    wire [23:0] stride=chosen[31:24]==0 ? 24'd1 : {16'b0,chosen[31:24]};
    wire [23:0] delta=lookup_id-chosen[23:0];
    wire [23:0] rank=delta/stride;
    wire [23:0] pos=delta%stride;
    assign slot_addr=phase==SLOT ? chosen[49:32]+rank[17:0] : 0;
    assign shape_addr=phase==SHAPE ? descriptor[25:11] : 0;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin
            phase<=OFF; lo<=0; hi<=0; count<=0; lookup_id<=0; chosen<=0;
            descriptor<=0; normalized<=0; first_id<=0;
        end else case(phase)
          OFF:if(load && key!=0 && key<=LAST)begin
              lookup_id<=key; lo<=0; hi<=13516; phase<=SEARCH;
          end
          SEARCH:begin
              if(lo<hi)begin
                  if(header[23:0]<=lookup_id)begin chosen<=header; lo<=middle+14'd1; end
                  else hi<=middle;
              end
              if(count==13)phase<=SLOT;
              count<=count+4'd1;
          end
          SLOT:begin
              first_id<=lookup_id-pos;descriptor<=slot[25:0];phase<=SHAPE;
          end
          SHAPE:begin normalized<=shape[112:0];phase<=RUN;end
          RUN:phase<=RUN;
          default:phase<=OFF;
        endcase
    end
    wire [23:0] distance=key-first_id;
    assign ready=phase==RUN && key>=first_id && distance<stride &&
                 (saved!=0 || offer==lookup_id);
    wire [7:0] base=distance[7:0];
    wire [7:0] real_count=base+descriptor[7:0];
    wire [127:0] expanded;
    assign expanded[127:112]={4'd9,descriptor[10:8],real_count,normalized[112]};
    genvar i;
    generate for(i=0;i<7;i=i+1)begin: shift
        wire [15:0] cell_value=normalized[16*i+:16];
        assign expanded[16*i+:16]=cell_value==16'h00ff ? 16'h00ff :
                    {cell_value[15:8]+base,cell_value[7:0]+base};
    end endgenerate
    wire [127:0] requested;
    wire [7:0] new_base=requested[120:113]-descriptor[7:0];
    wire [23:0] target=first_id+{16'd0,new_base};
    wire wr;
    assign write_enable=wr && ready && target>=first_id && target-first_id<stride;
    assign new_word=write_enable ? target : 24'd0;
    // The existing sequencer remains the sole authority. Movement changes
    // the common position only. The directory and slot remain valid.
    listener previous(
      .clk(clk),.reset_n(reset_n),.stop(stop),.bound(bound && ready),
      .request(request),.code(code),.confirm(confirm),.owner_code(owner_code),
      .permit(permit),.allow_capacity(allow_capacity),.allow_move(allow_move),
      .source_quiet(source_quiet),.source_bound(source_bound),.offer(expanded),
      .saved(saved==0 ? 128'd0 : expanded),.write_done(write_done && write_enable),
      .old_enabled(old_enabled),.write_enable(wr),.new_word(requested),
      .private_count(private_count),.private_capacity(private_capacity),
      .visible(visible),.held(held),.word(word));
endmodule
