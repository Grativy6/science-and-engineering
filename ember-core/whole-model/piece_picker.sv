// Fixed temperature .78 and top-p .96. Exponential ROM entries are
// round(2^48 * exp(-index / (4096*.78))). Read ports are combinational.
// The seed stream follows Ember's existing classroom replay.
module piece_picker(
    input wire clk, reset_n, input wire [31:0] seed,
    input wire store, input wire [8:0] score_id,input wire [31:0] score,
    input wire launch, output wire [17:0] exp_address,
    input wire [48:0] exp_lo,exp_hi,
    output reg done,fault,output reg [8:0] chosen,top_id,kept,
    output wire [31:0] draw
);
    localparam IDLE=0, MAXIMUM=1, MASS=2, SCAN=3, TAKE=4, DRAW=5;
    reg [2:0] phase;
    reg [8:0] i,best,rank_no;
    reg [479:0] used;
    reg [31:0] scores[0:479];
    reg [48:0] mass[0:479];
    reg [57:0] prefix[0:479];
    reg [8:0] order_id[0:479];
    reg [57:0] total,subtotal;
    reg [31:0] max_key,best_key,rng;
    reg signed [41:0] max_val;
    reg found;
    // All values on this route are finite. Compare the binary32 values
    // directly, retaining the lower index on equal scores.
    function automatic [31:0] ordered(input [31:0] x);
        ordered=(x[30:0]==0)?32'h80000000:(x[31]?~x:(x^32'h80000000));
    endfunction
    function automatic signed [41:0] fixed24(input [31:0] x);
        integer shift;
        reg [41:0] m;
        begin
            shift=x[30:23]-126;
            m={18'b0,1'b1,x[22:0]};
            if(x[30:0]==0)m=0;
            else if(shift<0)m=m>>(-shift);else m=m<<shift;
            fixed24=x[31]?-$signed(m):$signed(m);
        end
    endfunction
    wire [31:0] cur=scores[i];
    wire [31:0] cur_key=ordered(cur);
    wire [41:0] delta=(phase==MASS)?(max_val-fixed24(cur)):0;
    wire far_tail=delta>=(42'd32<<24);
    assign exp_address=far_tail?18'd131072:delta[29:12];
    wire [60:0] weighted=(exp_lo-exp_hi)*delta[11:0];
    wire [48:0] prob=far_tail?0:exp_lo-(weighted[60:12]+weighted[11]);
    wire [57:0] next_sum=subtotal+mass[best];
    wire [63:0] lhs=64'd25*next_sum;
    wire [63:0] rhs=64'd24*total;
    wire [31:0] r1=rng^(rng<<13);
    wire [31:0] r2=r1^(r1>>17);
    wire [31:0] r3=r2^(r2<<5);
    wire [89:0] threshold=subtotal*rng;
    assign draw=rng;
    always @(posedge clk) begin
        done<=0;
        if(!reset_n)begin
            phase<=IDLE;i<=0;best<=0;rank_no<=0;found<=0;total<=0;subtotal<=0;
            used<=0;max_key<=0;best_key<=0;max_val<=0;chosen<=0;top_id<=0;kept<=0;
            rng<=seed==0?1:seed;fault<=0;
        end else begin
            if(store)begin
                if(phase!=IDLE || score_id>=480 || score[30:23]>143)fault<=1;
                else scores[score_id]<=score;
            end
            case(phase)
                IDLE:if(launch)begin
                    phase<=MAXIMUM;max_key<=0;i<=0;used<=0;total<=0;subtotal<=0;rank_no<=0;
                end
                MAXIMUM:begin
                    if(i==0||cur_key>max_key)begin max_val<=fixed24(cur);max_key<=cur_key;top_id<=i;end
                    if(i==479)begin i<=0;phase<=MASS;end else i<=i+1'b1;
                end
                MASS:begin
                    mass[i]<=prob;total<=total+prob;
                    if(i==479)begin i<=0;phase<=SCAN;found<=0;end else i<=i+1'b1;
                end
                SCAN:begin
                    if(!used[i] && (!found || cur_key>best_key))begin best<=i;best_key<=cur_key;found<=1;end
                    if(i==479)begin i<=0;phase<=TAKE;end else i<=i+1'b1;
                end
                TAKE:begin
                    if(!found || total==0)fault<=1;
                    prefix[rank_no]<=next_sum;order_id[rank_no]<=best;
                    used[best]<=1;subtotal<=next_sum;
                    if(lhs>=rhs)begin
                        kept<=rank_no+1'b1;rng<=r3;i<=0;phase<=DRAW;
                    end else if(rank_no==479)fault<=1;
                    else begin rank_no<=rank_no+1'b1;found<=0;phase<=SCAN;end
                end
                DRAW:begin
                    if(prefix[i]>threshold[89:32])begin
                        chosen<=order_id[i];done<=1;phase<=IDLE;
                    end else if(i>=rank_no)fault<=1;
                    else i<=i+1'b1;
                end
                default:fault<=1;
            endcase
        end
    end
endmodule
