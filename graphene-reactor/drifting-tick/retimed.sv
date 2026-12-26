// Drifting Tick. Standalone handoff variant. Use one partition for the entire attempt.
// Same checkpoint width, different group boundaries. No hot switch on reset.
// A and B are independent nonvolatile byte locations. Selector 00 reads B,
// every other selector reads A. At reset use the persistent image, never
// a factory reload. The adapter quiesces writes before releasing reset.
// Memory consumes one request on wr && done. It must make the updated byte
// readable before the next edge. Changes elsewhere, stale acknowledgments,
// and false completion are excluded by the test contract.
module handoff #(
    parameter [3:0] SOURCE=4'd9
)(
    input wire clk, reset_n,
    input wire [7:0] bank_a, bank_b, selector,
    output wire wr, output wire [1:0] address, output wire [7:0] data,
    input wire done,
    input wire first_valid, input wire [21:0] first, input wire first_attempt,
    input wire second_valid, input wire [22:0] second, input wire second_attempt,
    input wire confirmed_gap,
    output wire take_first, take_second, stable, waiting, attempt,
    output wire [4:0] saved_slot, output wire [2:0] latest,
    output wire offer, output wire [5:0] frame,
    input wire ack, input wire [5:0] reply_frame,
    output wire hold
);
    localparam [3:0] BOOT=0, ARM=1, RIGHT=2, LEFT=3, REBUILD=4, WRITE=5,
                     CHECK=6, PUBLISH=7, VERIFY=8, SEND=9, FAULT=10;
    reg [3:0] state;
    reg [22:0] sample_value;
    reg [23:0] offset;
    reg [4:0] count;
    reg [7:0] draft;
    reg destination;
    wire selected=(selector==0);
    wire [7:0] image=selected ? bank_b : bank_a;
    wire [7:0] staging=destination ? bank_b : bank_a;

    // Decode division by 22 with four fixed subtracts.
    wire [7:0] r8=image>=176 ? image-8'd176 : image;
    wire [7:0] r4=r8>=88 ? r8-8'd88 : r8;
    wire [7:0] r2=r4>=44 ? r4-8'd44 : r4;
    wire [7:0] r1=r2>=22 ? r2-8'd22 : r2;
    wire [3:0] pair_index={image>=176,r8>=88,r4>=44,r2>=22};
    assign latest=pair_index[3:1];
    assign attempt=pair_index[0];
    assign saved_slot=r1[4:0]; // zero = ready, 1 through 21 = saved state + 1
    assign waiting=(saved_slot!=0);
    assign hold=reset_n && state==FAULT;
    assign stable=reset_n && (state==ARM || state==SEND);
    assign take_first=reset_n && state==ARM && !waiting && first_valid && first_attempt!=attempt;
    assign take_second=reset_n && state==ARM && waiting && second_valid && second_attempt==attempt;
    assign wr=reset_n && (state==WRITE || state==PUBLISH);
    assign address=(state==PUBLISH) ? 2'd2 : {1'b0,destination};
    assign data=(state==PUBLISH) ? (destination ? 8'h00 : 8'hff) : draft;
    assign offer=reset_n && state==SEND;
    wire [2:0] unpacked_last=latest-3'd1;
    assign frame={SOURCE,unpacked_last[1:0]}; // meaningful only with offer

    function automatic [7:0] packed_image(input [2:0] prev,input epoch,input [4:0] slot);
        reg [7:0] x;
        begin
            x={4'b0,prev,epoch};
            packed_image=(x<<4)+(x<<2)+(x<<1)+{3'b0,slot};
        end
    endfunction
    function automatic [23:0] times55(input [23:0] x);
        times55=(x<<6)-(x<<3)-x;
    endfunction
    function automatic [23:0] left_next(input [23:0] x);
        reg [31:0] y;
        begin
            y={8'b0,x};
            if (x<7) left_next=(y<<1)+1;
            else if(x<47) left_next=((y<<4)-y+5)>>3;
            else left_next=(((y<<7)-(y<<3)-(y<<1)-y)>>5)-74;
        end
    endfunction
    function automatic [23:0] revised_cost(input [23:0] x);
        reg [31:0] y;
        begin
            y={8'b0,x};
            revised_cost=((y<<8)-(y<<5)-(y<<1)-y+109)>>7;
        end
    endfunction
    wire [23:0] right_offset=(times55(offset)>>4)+1536;
    wire [23:0] left_offset=left_next(offset);
    // All comparisons use the saved slot and the latched second sample.
    wire [23:0] cutoff=saved_slot==1 ? 0 :
        saved_slot<=15 ? 5432410+revised_cost(offset) : 6398900-offset;
    wire verdict=({1'b0,sample_value}>=cutoff);
    wire new_turn=(latest==0) || !unpacked_last[1];
    wire [2:0] completed={1'b0,new_turn,verdict}+3'd1;

    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) begin
            state<=BOOT;sample_value<=0;offset<=0;count<=0;draft<=0;destination<=0;
        end else case(state)
            BOOT: begin
                if(image>=220) state<=FAULT;
                else if(!waiting && latest!=0) state<=SEND;
                else state<=ARM;
            end
            ARM: if(take_first) begin
                destination<=!selected;
                sample_value<={1'b0,first};offset<=0;count<=0;
                if(first<1153926) begin
                    draft<=packed_image(latest,!attempt,1);state<=WRITE;
                end else state<=RIGHT;
            end else if(take_second) begin
                destination<=!selected;
                sample_value<=second;offset<=0;
                if(confirmed_gap) begin
                    // The adapter has drained this attempt. No new verdict.
                    draft<=packed_image(latest,attempt,0);state<=WRITE;
                end else begin
                    count <= (saved_slot<=1) ? 0 : (saved_slot<=15) ? saved_slot-2 : 21-saved_slot;
                    state<=REBUILD;
                end
            end
            RIGHT: begin
                if(sample_value>=1946880-offset) begin
                    draft<=packed_image(latest,!attempt,21-count);state<=WRITE;
                end else if(count==5) begin
                    count<=1;offset<=0;state<=LEFT;
                end else begin count<=count+1'b1;offset<=right_offset;end
            end
            LEFT: begin
                if(sample_value<1153926+left_offset) begin
                    draft<=packed_image(latest,!attempt,count+1'b1);state<=WRITE;
                end else if(count==13) begin
                    draft<=packed_image(latest,!attempt,15);state<=WRITE;
                end else begin count<=count+1'b1;offset<=left_offset;end
            end
            REBUILD: if(count==0) begin
                draft<=packed_image(completed,attempt,0);state<=WRITE;
            end else begin
                count<=count-1'b1;offset <= (saved_slot<=15) ? left_offset : right_offset;
            end
            WRITE: if(done) state<=CHECK;
            CHECK: state<=(staging==draft && selected!=destination) ? PUBLISH : FAULT;
            PUBLISH: if(done) state<=VERIFY;
            VERIFY: begin
                if(image!=draft || selected!=destination) state<=FAULT;
                else if(!waiting && latest!=0) state<=SEND;
                else state<=ARM;
            end
            SEND: if(ack && reply_frame==frame) state<=ARM;
            default: state<=FAULT;
        endcase
    end
endmodule
