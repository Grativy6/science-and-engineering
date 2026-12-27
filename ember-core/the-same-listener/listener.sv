// One trusted audience, serialized source and atomic retention. Only
// visible/held/word and their clock positions are the recipient's interface.
// Code 7 is a cutover. Zero is reserved for a still-valid, bound predecessor.
// The snapshot compiler and arbiter are in the trusted memory fixture.
module listener(
    input wire clk,reset_n,stop,bound,
    input wire request, input wire [3:0] code,
    input wire confirm,input wire [3:0] owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,
    input wire source_quiet,source_bound,input wire [127:0] offer,
    input wire [127:0] saved,input wire write_done,
    output wire old_enabled,write_enable,output wire [127:0] new_word,
    output wire [7:0] private_count,output wire [2:0] private_capacity,
    output wire visible,held,output wire [15:0] word
);
    // Bits 0..111 contain seven (min,max) pairs in ascending capacity order.
    // min=255,max=0 is an empty row. 112 = common residue within every row.
    // 113..120 = actual stock, 121..123 = actual capacity, 124..127 = format 9.
    function automatic valid(input [127:0] r);
        integer i;
        reg [7:0] lo,hi;
        reg member,canonical;
        begin
            member=0; canonical=r[127:124]==4'd9;
            for(i=0;i<7;i=i+1)begin
                lo=r[i*16+:8]; hi=r[i*16+8+:8];
                if(lo>hi && {hi,lo}!=16'h00ff)canonical=0;
                if(r[123:121]==i[2:0]+3'd1 && r[120:113]>=lo && r[120:113]<=hi)member=1;
            end
            valid=canonical && member;
        end
    endfunction
    localparam [2:0] DRAIN=0,IDLE=1,REVIEW=2,SCAN=3,STORE=4,VERIFY=5,FAULT=6;
    reg [2:0] phase,index;
    reg [3:0] job;
    reg [127:0] snapshot,proposed;
    reg [15:0] common,reply;
    reg observed,conflict,strobe,refused;
    wire awake=reset_n && !stop;
    wire legacy=bound && saved==0 && source_bound;
    wire live=bound && valid(saved);
    assign private_count=awake && live ? saved[120:113] : 0;
    assign private_capacity=awake && live ? saved[123:121] : 0;
    assign old_enabled=awake && legacy && phase==IDLE && !request && !confirm && !strobe;
    wire migration=job==7;
    wire query=job<7;
    wire adding=job>=8 && job<=10;
    wire moving=adding || (job>=11 && job<=13);
    wire [3:0] amount=adding ? job-4'd7 : job-4'd10;
    function automatic [8:0] shift_stock(input [7:0] n);
        shift_stock=adding ? {1'b0,n}+{5'b0,amount} : {1'b0,n}-{5'b0,amount};
    endfunction
    wire [8:0] current_shift=shift_stock(snapshot[120:113]);
    wire [6:0] address={index,4'd0};
    wire [7:0] low=snapshot[address+:8];
    wire [7:0] high=snapshot[address+7'd8+:8];
    wire active=low<=high;
    wire [2:0] k=index+3'd1;
    wire [8:0] shifted_low=shift_stock(low),shifted_high=shift_stock(high);
    wire ok0,ok1;
    wire [15:0] first,second;
    wire same=live && saved==snapshot;
    wire reads=awake && same && phase==SCAN && query && active;
    fruit_calc lower(low,k,job[2:0],permit,allow_capacity,reads,ok0,first);
    fruit_calc upper(high,k,job[2:0],permit,allow_capacity,reads,ok1,second);
    wire can_import=legacy && source_quiet && valid(offer) && snapshot==offer;
    wire permitted=migration ? can_import : same && (query ? ok0 && ok1 : moving && allow_move);
    wire disagreement=active && (first!=second || (observed && first!=common));
    wire unsafe_answer=conflict || disagreement || (job==3 && !snapshot[112]);
    wire out_of_range=active && (shifted_low[8] || shifted_high[8]);
    assign write_enable=awake && phase==STORE && permitted && valid(proposed);
    assign new_word=write_enable ? proposed : 0;
    assign visible=awake && strobe;
    assign held=visible && refused;
    assign word=visible && !refused ? reply : 0;

    always @(posedge clk or negedge awake)begin
        if(!awake)begin
            phase<=DRAIN; index<=0; job<=15; snapshot<=0; proposed<=0;
            observed<=0; conflict<=0; common<=0; strobe<=0; refused<=0; reply<=0;
        end else begin
            strobe<=0; refused<=0; reply<=0;
            case(phase)
              DRAIN:if(!request && !confirm && (legacy || live))phase<=IDLE;
              IDLE:begin
                if(confirm || !(legacy || live))phase<=DRAIN;
                else if(request)begin
                    if(code==7 ? legacy && source_quiet && valid(offer) : live && code<=13)begin
                        job<=code;
                        snapshot<=code==7 ? offer : saved;
                        phase<=REVIEW;
                    end else phase<=DRAIN;
                end
              end
              REVIEW:begin
                if(!permitted || (confirm && owner_code!=job))phase<=DRAIN;
                else if(confirm)begin
                    index<=0; conflict<=0; observed<=0; common<=0;
                    if(migration)begin proposed<=snapshot; phase<=STORE; end
                    else begin
                        proposed<={snapshot[127:121],current_shift[7:0],snapshot[112:0]};
                        phase<=SCAN;
                    end
                end
              end
              SCAN:begin
                if(!permitted)phase<=DRAIN;
                else begin
                    // Always scan all seven rows, including empty ones and after a disagreement.
                    if(active && !observed)begin common<=first; observed<=1; end
                    if(active && moving)proposed[address+:16]<={shifted_high[7:0],shifted_low[7:0]};
                    conflict<=conflict || (query ? disagreement : out_of_range);
                    if(index<6)index<=index+3'd1;
                    else if(query)begin
                        strobe<=1; refused<=unsafe_answer;
                        reply<=unsafe_answer ? 16'd0 : (observed ? common : first);
                        phase<=DRAIN;
                    end else if(conflict || out_of_range || current_shift[8])begin
                        strobe<=1; refused<=1; phase<=DRAIN;
                    end else phase<=STORE;
                end
              end
              STORE:begin
                if(!write_enable)phase<=DRAIN;
                else if(write_done)phase<=VERIFY;
              end
              VERIFY:begin
                if(!live || saved!=proposed)phase<=FAULT;
                else begin
                    if(migration || allow_move)begin strobe<=1; reply<=16'd1; end
                    phase<=DRAIN;
                end
              end
              default:phase<=FAULT;
            endcase
        end
    end
endmodule
