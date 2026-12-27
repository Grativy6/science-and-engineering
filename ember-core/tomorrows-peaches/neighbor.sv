// One trusted reader for one audience, provisioned before any answer.
// Saved word [11:9]=capacity (zero is blank) [8]=private member [7:0]=lower.
// This version stores the protected count as a base plus its member bit.
// Public interface is limited to a named request and the final response.
module fruit_calc(
    input wire [7:0] n,input wire [2:0] k,q,input wire [5:0] permit,
    input wire allow_capacity,input wire enable,
    output wire allowed,output wire [15:0] word
);
    function automatic [15:0] record(input [9:0] value,input [5:0] mask,input granted);
        record={granted ? mask : 6'b0, value+10'd1};
    endfunction
    wire [159:0] bank={64'd0,
        record(125,6'h08,permit[5]),record(40,6'h0c,permit[4]),
        record(150,6'h0c,permit[3]),record(2,6'h0a,permit[2]),
        record({2'b0,n},6'h0f,permit[1]),record({7'b0,k},6'h0f,permit[0])};
    wire [2:0] tool=q<=3 ? 3'd0 : q-3'd3;
    wire [9:0] required;
    wire eligible;
    wire [39:0] answer;
    library_policy rights(bank,tool,required,,eligible);
    assign allowed=q==0 ? allow_capacity && permit[0] : q<7 && eligible;
    library_math calc(bank,required,enable && q!=0 && allowed,tool,answer);
    assign word=!enable || !allowed ? 16'd0 : q==0 ? {13'd0,k} :
        q==2 || q==5 ? answer[35:20] : q==3 ? answer[15:0] :
        {answer[27:20],answer[7:0]};
endmodule

module neighbor(
    input wire clk,reset_n,stop,
    input wire request,input wire [3:0] code,
    input wire confirm,input wire [3:0] owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,bound,
    input wire [11:0] saved,input wire write_done,
    output wire write_enable,output wire [11:0] new_word,
    output wire [7:0] private_count,
    output wire visible,held,output wire [15:0] word
);
    // 0..6 are the established seven questions. 8..10 request +1..+3.
    // 11..13 request -1..-3. A request alone can never change stock.
    localparam [2:0] DRAIN=0,IDLE=1,REVIEW=2,DECIDE=3,STORE=4,VERIFY=5,FAULT=6;
    reg [2:0] state;
    reg [3:0] job;
    reg [11:0] before_word;
    reg strobe,refused;
    reg [15:0] reply;
    wire awake=reset_n && !stop;
    wire usable=bound && saved[11:9]!=0 && saved[7:0]!=255;
    // This output stays with the trusted inventory. It is never a reply.
    assign private_count=awake && usable ? saved[7:0]+{7'b0,saved[8]} : 8'd0;
    wire same=usable && saved==before_word;
    wire [7:0] low=before_word[7:0];
    wire [2:0] k=before_word[11:9];
    wire reading=job<7;
    wire adding=job>=8 && job<=10;
    wire moving=adding || (job>=11 && job<=13);
    wire [3:0] amount=adding ? job-4'd7 : job-4'd10;
    wire [8:0] wide=adding ? {1'b0,low}+{5'd0,amount} : {1'b0,low}-{5'd0,amount};
    // Underflow becomes >=256. The high member must still fit as well.
    wire fits=moving && wide<9'd255;
    wire [11:0] replacement={before_word[11:8],wide[7:0]};
    wire [15:0] first,second;
    wire ok0,ok1;
    wire compute=awake && state==DECIDE && reading && same;
    fruit_calc a(low,k,job[2:0],permit,allow_capacity,compute,ok0,first);
    fruit_calc b(low+8'd1,k,job[2:0],permit,allow_capacity,compute,ok1,second);
    wire authorized=reading ? ok0 && ok1 : moving && allow_move;
    assign write_enable=awake && state==STORE && same && fits && allow_move;
    assign new_word=write_enable ? replacement : 12'd0;
    assign visible=awake && strobe;
    assign held=visible && refused;
    assign word=visible && !refused ? reply : 16'd0;

    always @(posedge clk or negedge awake)begin
        if(!awake)begin
            state<=DRAIN; job<=7; before_word<=0;
            strobe<=0; refused<=0; reply<=0;
        end else begin
            strobe<=0; refused<=0; reply<=0;
            case(state)
              DRAIN:if(!request && !confirm && usable)state<=IDLE;
              IDLE:begin
                if(!usable || confirm)state<=DRAIN;
                else if(request)begin
                    if(code<7 || (code>=8 && code<=13))begin
                        job<=code; before_word<=saved; state<=REVIEW;
                    end else state<=DRAIN;
                end
              end
              REVIEW:begin
                if(!same || !authorized)state<=DRAIN;
                else if(confirm)state<=owner_code==job ? DECIDE : DRAIN;
              end
              DECIDE:begin
                if(!same || !authorized)state<=DRAIN;
                else if(reading)begin
                    strobe<=1; refused<=first!=second;
                    reply<=first==second ? first : 16'd0;
                    state<=DRAIN;
                end else if(!fits)begin
                    // Both histories see the same rejected stock change.
                    strobe<=1; refused<=1; state<=DRAIN;
                end else state<=STORE;
              end
              STORE:begin
                if(!write_enable)state<=DRAIN;
                else if(write_done)state<=VERIFY;
              end
              VERIFY:begin
                if(saved!=replacement || !usable)state<=FAULT;
                else begin
                    // A cancellation can still suppress the receipt after commit.
                    if(allow_move)begin strobe<=1; reply<=16'd1; end
                    state<=DRAIN;
                end
              end
              default:state<=FAULT;
            endcase
        end
    end
endmodule
