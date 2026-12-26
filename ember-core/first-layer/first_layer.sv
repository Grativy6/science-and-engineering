// Memory-mapped layer unit for the original Ember Core. External ports
// present one scalar of input, recurrent state or weight per clock.
// Each row is [136 inputs, input bias, 1284 feedback weights, feedback bias].
module first_layer(
    input wire clk,reset_n,fused,
    output wire [7:0] pc, output wire busy,halted,trap,
    output wire [22:0] coeff_address, output wire [10:0] vector_address,
    output reg [10:0] cell_index, output reg [1:0] gate_index,
    input wire [31:0] weight_data,vector_data,prior_cell,
    output wire [17:0] curve_index, input wire [48:0] curve_lo,curve_hi,
    output reg write_pair, output reg [31:0] hidden,cell_out,
    output reg gate_done,output reg [31:0] linear_out,activated_out,
    output reg [1:0] gate_out,
    output wire [3:0] stage_out
);
    localparam IDLE=0,DOT=1,ADD_PRODUCT=2,BIAS=3,COMBINE=4,CURVE=5,
               FC=6,IG=7,CELL=8,CELL_CURVE=9,HIDDEN=10,STOP=11;
    reg [3:0] stage;
    assign stage_out=stage;
    assign busy=stage!=IDLE;
    reg [10:0] col;
    wire [12:0] row=gate_index*1284+cell_index;
    assign coeff_address=row*1422+col;
    assign vector_address=col<=135?col:(col>=137 && col<=1420?col-1'b1:0);

    // Same 16-bit ISA and register file. One store kicks off one output
    // unit. The following busy poll keeps the core out of the coefficient path.
    reg [15:0] inst;
    always @* case(pc)
        0:inst=16'h1200; // MOVI r1,0
        1:inst=16'h2400; // LD   r2,[r0+0]  -> 1284
        2:inst=16'h3201; // ST   r1,[r0+1]  -> launch
        3:inst=16'h2602; // LD   r3,[r0+2]  -> busy
        4:inst=16'h563e; // BNE  r3,r0,-2
        5:inst=16'h4241; // ADDI r1,r1,1
        6:inst=16'h52bb; // BNE  r1,r2,-5
        7:inst=16'h0000; // HALT
        default:inst=16'hf000;
    endcase
    wire [8:0] io;
    wire [31:0] read_port=io==0 ? 32'd1284 : {31'b0,busy};
    wire [31:0] value,unused;
    wire wr,cpu_trap;
    ember_core cpu(clk,reset_n,pc,inst,io,read_port,wr,value,halted,cpu_trap,unused);
    reg [31:0] acc,first_sum,product,linear,arg,inp,forget,candidate,outgate,fc,ig,ct;
    reg [31:0] a,b,c;
    localparam ONE=32'h3f800000;
    always @* begin
        a=0;b=ONE;c=0;
        case(stage)
            DOT:begin a=weight_data;b=vector_data;c=fused?acc:0;end
            ADD_PRODUCT:begin a=product;c=acc;end
            BIAS:begin a=acc;c=weight_data;end
            COMBINE:begin a=first_sum;c=acc;end
            FC:begin a=forget;b=prior_cell;end
            IG:begin a=inp;b=candidate;end
            CELL:begin a=fc;c=ig;end
            HIDDEN:begin a=outgate;b=ct;end
            default:begin end
        endcase
    end
    wire [31:0] result,nonlinear;
    wire math_fault,curve_fault;
    row_mac mac(a,b,c,result,math_fault);
    row_curve fun(arg,stage==CELL_CURVE||gate_index==2,curve_index,curve_lo,curve_hi,nonlinear,curve_fault);
    assign trap=cpu_trap||stage==STOP;
    always @(posedge clk) begin
        write_pair<=0;gate_done<=0;
        if(!reset_n)begin
            stage<=IDLE;cell_index<=0;gate_index<=0;col<=0;arg<=0;acc<=0;
            first_sum<=0;product<=0;linear<=0;inp<=0;forget<=0;candidate<=0;
            outgate<=0;fc<=0;ig<=0;ct<=0;cell_out<=0;hidden<=0;
            linear_out<=0;activated_out<=0;gate_out<=0;
        end else if(cpu_trap||math_fault||((stage==CURVE||stage==CELL_CURVE)&&curve_fault)
                  ||(wr&&(busy||io!=1||value>=1284)))stage<=STOP;
        else case(stage)
            IDLE:if(wr)begin
                cell_index<=value[10:0];col<=0;acc<=0;gate_index<=0;stage<=DOT;
            end
            DOT,ADD_PRODUCT:begin
                if(stage==DOT&&!fused)begin product<=result;stage<=ADD_PRODUCT;end
                else begin
                    acc<=result;col<=col+1'b1;
                    stage<=(col==135||col==1420)?BIAS:DOT;
                end
            end
            BIAS:if(col==136)begin first_sum<=result;acc<=0;col<=137;stage<=DOT;end
                 else begin acc<=result;stage<=COMBINE;end
            COMBINE:begin linear<=result;arg<=result;stage<=CURVE;end
            CURVE:begin
                gate_done<=1;linear_out<=linear;activated_out<=nonlinear;gate_out<=gate_index;
                case(gate_index)
                    0:inp<=nonlinear;1:forget<=nonlinear;
                    2:candidate<=nonlinear;3:outgate<=nonlinear;
                endcase
                if(gate_index==3)stage<=FC;
                else begin gate_index<=gate_index+1'b1;col<=0;acc<=0;stage<=DOT;end
            end
            FC:begin fc<=result;stage<=IG;end
            IG:begin ig<=result;stage<=CELL;end
            CELL:begin cell_out<=result;arg<=result;stage<=CELL_CURVE;end
            CELL_CURVE:begin ct<=nonlinear;stage<=HIDDEN;end
            HIDDEN:begin hidden<=result;write_pair<=1;stage<=IDLE;end
            default:stage<=STOP;
        endcase
    end
endmodule
