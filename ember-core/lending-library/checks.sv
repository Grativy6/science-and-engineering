// Reference built from flat input lists, independent of the recipe graph.
module mark(input wire [159:0] r,input wire [2:0] job,
            output reg [9:0] deps,output wire ok);
    wire [9:0] allow;
    wire [15:0] w0=r[0+:16];
    assign allow[0]=w0[9:0]>=2 && w0[9:0]<=8 && (w0[15:10] & 6'd48)==0 && (|(w0[15:10] & (6'd1<<job)));
    wire [15:0] w1=r[16+:16];
    assign allow[1]=w1[9:0]>=1 && w1[9:0]<=256 && (w1[15:10] & 6'd48)==0 && (|(w1[15:10] & (6'd1<<job)));
    wire [15:0] w2=r[32+:16];
    assign allow[2]=w2[9:0]>=2 && w2[9:0]<=9 && (w2[15:10] & 6'd53)==0 && (|(w2[15:10] & (6'd1<<job)));
    wire [15:0] w3=r[48+:16];
    assign allow[3]=w3[9:0]>=2 && w3[9:0]<=501 && (w3[15:10] & 6'd51)==0 && (|(w3[15:10] & (6'd1<<job)));
    wire [15:0] w4=r[64+:16];
    assign allow[4]=w4[9:0]>=1 && w4[9:0]<=1001 && (w4[15:10] & 6'd51)==0 && (|(w4[15:10] & (6'd1<<job)));
    wire [15:0] w5=r[80+:16];
    assign allow[5]=w5[9:0]>=1 && w5[9:0]<=1001 && (w5[15:10] & 6'd55)==0 && (|(w5[15:10] & (6'd1<<job)));
    wire [15:0] w6=r[96+:16];
    assign allow[6]=w6[9:0]>=1 && w6[9:0]<=1001 && (w6[15:10] & 6'd15)==0 && (|(w6[15:10] & (6'd1<<job)));
    wire [15:0] w7=r[112+:16];
    assign allow[7]=w7[9:0]>=2 && w7[9:0]<=501 && (w7[15:10] & 6'd15)==0 && (|(w7[15:10] & (6'd1<<job)));
    wire [15:0] w8=r[128+:16];
    assign allow[8]=w8[9:0]>=2 && w8[9:0]<=32 && (w8[15:10] & 6'd31)==0 && (|(w8[15:10] & (6'd1<<job)));
    wire [15:0] w9=r[144+:16];
    assign allow[9]=w9[9:0]>=2 && w9[9:0]<=1001 && (w9[15:10] & 6'd31)==0 && (|(w9[15:10] & (6'd1<<job)));
    always @* case(job)
        0:deps=3;1:deps=7;2:deps=27;3:deps=63;
        4:deps=192;5:deps=960;default:deps=0;
    endcase
    assign ok=job<6 && (deps&~allow)==0;
endmodule

module policy_check(input wire [159:0] records,input wire [2:0] tool,output wire bad);
    wire [9:0] uses,deps;
    wire [5:0] common;
    wire pass,ok;
    library_policy dut(records,tool,uses,common,pass);
    mark spec(records,tool,deps,ok);
    assign bad=uses!=deps || pass!=ok;
endmodule

// A trusted confirmation must match a fresh proposed recipe. The
// observer does not consult the chip's pending state to issue a ticket.
module check_release(
    input wire clk,reset_n,stop,request,nv_done,
    input wire [2:0] requested_tool,panel,confirmed_tool,verified_capacity,
    input wire [3:0] id,input wire [9:0] value,input wire [5:0] rights,
    input wire [159:0] records,output wire bad,success
);
    wire write_nv,ready,pending,held;
    wire [3:0] address;wire [15:0] data;
    wire [2:0] named_tool,phase;
    wire [5:0] pulse;wire [239:0] ports;
    librarian subject(.*);
    reg released=0,waiting=0,voted=0;
    reg [2:0] saved_job=7;
    reg [5:0] due=0;
    wire permitted;
    mark expected(records,saved_job,,permitted);
    always @(posedge clk)begin
        if(!reset_n || stop)begin
            released<=0;waiting<=0;voted<=0;due<=0;saved_job<=7;
        end else begin
            due<=0;
            if(!request && panel==0)released<=1;
            if(ready && request && panel==0 && requested_tool<6)begin
                saved_job<=requested_tool;waiting<=released;voted<=0;released<=0;
            end
            if(panel>=2)begin waiting<=0;voted<=0;end
            else if(panel==1 && waiting)begin
                waiting<=0;voted<=confirmed_tool==saved_job;
            end
            if(voted && panel==0 && permitted)due<=6'd1<<saved_job;
            if(|pulse || (panel==1 && confirmed_tool!=saved_job))voted<=0;
        end
    end
    assign bad=(|pulse && (pulse!=due || !reset_n || stop || write_nv || held)) ||
               (pending && (!waiting || saved_job!=named_tool)) ||
               (|(pulse & (pulse-1'b1)));
    assign success=pulse==6'd8;
endmodule
