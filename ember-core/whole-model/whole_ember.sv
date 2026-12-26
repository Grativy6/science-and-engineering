// Whole-model datapath. Original Ember CPU and row arithmetic are reused.
// All external data ports are read-only ROMs. Prompt tokens are provided
// once. After the prefix, the picker and feedback path live in this circuit.
module whole_ember(
    input wire clk,reset_n,fused, input wire [31:0] seed,
    input wire [15:0] prompt_length,output wire [15:0] prompt_address,
    input wire [8:0] prompt_value,
    output wire [15:0] embedding_address,input wire [31:0] embedding,
    output wire [22:0] coeff_address,input wire [127:0] coefficient,
    output wire [17:0] curve_address,exp_address,
    input wire [48:0] curve_lo,curve_hi,exp_lo,exp_hi,
    output wire [7:0] pc, output wire halted,trap,
    output wire [8:0] token, output reg [15:0] time_index,
    output reg [11:0] job,output reg [11:0] col,output reg [4:0] stage,
    output wire write_pair,write_logit,output wire [8:0] score_address,
    output wire [31:0] score,hidden_out,cell_out,
    output wire [127:0] sums,gates,
    output wire choice_valid,output wire [8:0] choice,top_id,kept,
    output wire [31:0] draw, output reg [7:0] generated
);
    localparam IDLE=0,DOT=1,ACC=2,BIAS=3,MERGE=4,CURVE=5,
               FC=6,IG=7,CELL=8,CT=9,HID=10,PROJECT=11,
               PICK=12,WAIT_PICK=13,ERROR=14;
    wire busy=stage!=IDLE;
    wire second=(job>=1284 && job<2492);
    wire head=job>=2492;
    wire [11:0] first_bias=head?1208:(second?1284:136);
    wire [11:0] final_bias=head?1208:(second?2493:1421);
    wire recurrent=col>first_bias;
    wire [11:0] j=recurrent?(col-first_bias-1'b1):col;
    wire [8:0] io;
    wire [31:0] cpu_data,unused;
    wire cpu_wr,cpu_fault;
    reg [15:0] inst;
    reg finished,bank;
    // Program: launch 2492 recurrent cells and 120 groups of four scores.
    // Then either advance the prompt or sample, and repeat until EOS or cap.
    always @* case(pc)
        0:inst=16'h1200; 1:inst=16'h2400; 2:inst=16'h3201;
        3:inst=16'h2602; 4:inst=16'h563e; 5:inst=16'h4241;
        6:inst=16'h52bb; 7:inst=16'h3003; 8:inst=16'h2602;
        9:inst=16'h563e; 10:inst=16'h2604; 11:inst=16'h5634;
        12:inst=16'h0000; default:inst=16'hf000;
    endcase
    wire [31:0] cpu_read=io==0?32'd2612:io==2?{31'd0,busy}:io==4?{31'd0,!finished}:0;
    ember_core cpu(clk,reset_n,pc,inst,io,cpu_read,cpu_wr,cpu_data,halted,cpu_fault,unused);
    assign prompt_address=(time_index<prompt_length)?time_index:0;
    assign token=(time_index<prompt_length)?prompt_value:choice;
    assign embedding_address=token*136+((job<1284 && col<136)?col:0);
    assign coeff_address=head ? (1284*1422+1208*2494+(job-2492)*1209+col):
                    second ? (1284*1422+(job-1284)*2494+col) : (job*1422+col);
    // Double-buffer all hidden/cell states. Only the first layer's newly
    // committed bank feeds the current second layer. Projection reads layer 2.
    wire [11:0] read_idx=head ? 1284+col : recurrent ? ((second?1284:0)+j):col;
    wire [31:0] hread,cread;
    wire read_bank=recurrent?bank:!bank;
    state_store mem(clk,write_pair,bank,read_bank,job,
        (stage==DOT && read_idx<2492)?read_idx:12'd0,hidden_out,cell_out,hread,cread);
    wire [31:0] vector=recurrent ? (time_index==0?0:hread) :
                       (job<1284?embedding:hread);
    wire [31:0] previous=time_index==0?0:cread;
    reg [31:0] acc[0:3],prod[0:3],pre[0:3],z[0:3],gate[0:3];
    wire [31:0] res[0:3];
    wire [3:0] bad;
    reg [1:0] index;
    reg [31:0] fc,ig,cell_v,tanh_c;
    localparam ONE=32'h3f800000;
    genvar k;
    generate for(k=0;k<4;k=k+1)begin: units
        wire [31:0] wt=coefficient[32*k+:32];
        reg [31:0] x,y,t;
        always @* begin
            x=0;y=ONE;t=0;
            case(stage)
              DOT:begin x=wt;y=vector;t=fused?acc[k]:0;end
              ACC:begin x=prod[k];t=acc[k];end
              BIAS:begin x=acc[k];t=wt;end
              MERGE:begin x=pre[k];t=acc[k];end
              FC:if(k==0)begin x=gate[1];y=previous;end
              IG:if(k==0)begin x=gate[0];y=gate[2];end
              CELL:if(k==0)begin x=fc;t=ig;end
              HID:if(k==0)begin x=gate[3];y=tanh_c;end
              default:begin end
            endcase
        end
        row_mac alu(x,y,t,res[k],bad[k]);
        assign sums[32*k+:32]=z[k];
        assign gates[32*k+:32]=gate[k];
    end endgenerate
    wire [31:0] curve_result;
    wire curve_error,picker_error;
    row_curve activation(stage==CT?cell_v:z[index],stage==CT||index==2,
                         curve_address,curve_lo,curve_hi,curve_result,curve_error);
    assign trap=cpu_fault||stage==ERROR||picker_error;
    assign hidden_out=res[0];
    assign cell_out=cell_v;
    assign write_pair=reset_n && stage==HID && !(|bad);
    assign write_logit=reset_n && stage==PROJECT;
    assign score_address=(job-2492)*4+index;
    assign score=z[index];
    piece_picker sampler(clk,reset_n,seed,write_logit,score_address,score,
                         stage==PICK,exp_address,exp_lo,exp_hi,
                         choice_valid,picker_error,choice,top_id,kept,draw);
    integer l;
    always @(posedge clk) begin
        if(!reset_n)begin
            stage<=IDLE;col<=0;job<=0;bank<=0;time_index<=0;finished<=0;generated<=0;
            fc<=0;ig<=0;cell_v<=0;tanh_c<=0;index<=0;
            for(l=0;l<4;l=l+1)begin acc[l]<=0;prod[l]<=0;pre[l]<=0;z[l]<=0;gate[l]<=0;end
        end else if(cpu_fault || picker_error || (|bad) || token>=480 || prompt_length==0 ||
            prompt_length>65000 || ((stage==CURVE||stage==CT)&&curve_error) ||
            (cpu_wr && (busy || (io!=1 && io!=3) || (io==1 && cpu_data>=2612))))stage<=ERROR;
        else case(stage)
            IDLE:if(cpu_wr)begin
                if(io==1)begin
                    job<=cpu_data[11:0];col<=0;index<=0;
                    for(l=0;l<4;l=l+1)acc[l]<=0;
                    stage<=DOT;
                end else if(time_index+1<prompt_length)begin
                    time_index<=time_index+1'b1;bank<=!bank;
                end else stage<=PICK;
            end
            DOT,ACC:begin
                if(stage==DOT&&!fused)begin
                    for(l=0;l<4;l=l+1)prod[l]<=res[l];
                    stage<=ACC;
                end else begin
                    for(l=0;l<4;l=l+1)acc[l]<=res[l];
                    col<=col+1'b1;
                    stage<=(col+1==first_bias || col+1==final_bias)?BIAS:DOT;
                end
            end
            BIAS:begin
                if(head)begin
                    for(l=0;l<4;l=l+1)z[l]<=res[l];
                    index<=0;stage<=PROJECT;
                end else if(!recurrent)begin
                    for(l=0;l<4;l=l+1)begin pre[l]<=res[l];acc[l]<=0;end
                    col<=col+1'b1;stage<=DOT;
                end else begin
                    for(l=0;l<4;l=l+1)acc[l]<=res[l];
                    stage<=MERGE;
                end
            end
            MERGE:begin
                for(l=0;l<4;l=l+1)z[l]<=res[l];
                index<=0;stage<=CURVE;
            end
            CURVE:begin gate[index]<=curve_result;index<=index+1'b1;if(index==3)stage<=FC;end
            FC:begin fc<=res[0];stage<=IG;end
            IG:begin ig<=res[0];stage<=CELL;end
            CELL:begin cell_v<=res[0];stage<=CT;end
            CT:begin tanh_c<=curve_result;stage<=HID;end
            HID:stage<=IDLE;
            PROJECT:begin index<=index+1'b1;if(index==3)stage<=IDLE;end
            PICK:stage<=WAIT_PICK;
            WAIT_PICK:if(choice_valid)begin
                generated<=generated+1'b1;
                if(choice==0 || generated==99)finished<=1;
                else begin time_index<=time_index+1'b1;bank<=!bank;end
                stage<=IDLE;
            end
            default:stage<=ERROR;
        endcase
    end
endmodule

// 2 banks of 2492 hidden/cell pairs, 32 bits each. The prior bank is
// ignored at time zero, and a full step overwrites every location.
module state_store(
    input wire clk,we,prior,read_bank,
    input wire [11:0] unit_id,ix,
    input wire [31:0] h,c,output wire [31:0] qh,qc
);
    reg [31:0] hidden[0:4983],cells[0:4983];
    wire [12:0] wr=(prior?0:2492)+unit_id;
    assign qh=hidden[(read_bank?2492:0)+ix];
    assign qc=cells[(prior?2492:0)+(unit_id<2492?unit_id:0)];
    always @(posedge clk)if(we)begin hidden[wr]<=h;cells[wr]<=c;end
endmodule
