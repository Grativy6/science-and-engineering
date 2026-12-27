// Explicit independent specification of the seven admissible headers.
// Treat all 155 bits symbolically. No reader output is assumed well behaved.
module rule_check(input wire [154:0] message,output wire bad);
    wire [2:0] actual;
    tray_rule decoder(message,actual);
    wire [4:0] n=message[148:144];
    integer j;
    reg good;
    reg [2:0] reference;
    always @* begin
        good=message[154:149]==0 && (n==5 || (n>=7 && n<=16 && message[53:45]==1));
        for(j=0;j<16;j=j+1)begin
            if(j<n)begin
                if(message[9*j+:9]==0 || message[9*j+:9]>=480)good=0;
            end else if(message[9*j+:9]!=0)good=0;
        end
        case(message[44:0])
            {9'd21,9'd18,9'd17,9'd20,9'd18}:reference=3'd1; // 02/03
            {9'd24,9'd18,9'd17,9'd22,9'd18}:reference=3'd2; // 04/06
            {9'd27,9'd18,9'd17,9'd24,9'd18}:reference=3'd3; // 06/09
            {9'd20,9'd19,9'd17,9'd26,9'd18}:reference=3'd4; // 08/12
            {9'd23,9'd19,9'd17,9'd18,9'd19}:reference=3'd5; // 10/15
            {9'd26,9'd19,9'd17,9'd20,9'd19}:reference=3'd6; // 12/18
            {9'd19,9'd20,9'd17,9'd22,9'd19}:reference=3'd7; // 14/21
            default:reference=0;
        endcase
    end
    assign bad=actual!=(good?reference:3'b000);
endmodule

module planner_check(input wire [7:0] quantity,input wire [2:0] capacity,output wire bad);
    wire known;
    wire [7:0] trays;
    wire [2:0] spare;
    pack_plan planner(.*);
    wire [10:0] places=trays*capacity;
    assign bad=(known!=(capacity!=0)) ||
               (!known && (trays!=0 || spare!=0)) ||
               (known && (places!=quantity+spare || spare>=capacity));
endmodule

// Arbitrary streams can disagree at every instant except the local
// CAPTURE edges. Equal codes at those edges suffice for equal home results.
module same_lesson(
    input wire clk,reset_n,done,input wire [2:0] command,left,right,
    input wire [4:0] measured_four,input wire [7:0] quantity,output wire bad
);
    reg boot=0;
    always @(posedge clk)boot<=1;
    wire [2:0] sample_b=command==1 ? left:right;
    wire [20:0] a,b;
    home_copy first(clk,boot && reset_n,command,left,measured_four,quantity,done,
        a[20:18],a[17:15],a[14],a[13],a[12],a[11],a[10:3],a[2:0]);
    home_copy second(clk,boot && reset_n,command,sample_b,measured_four,quantity,done,
        b[20:18],b[17:15],b[14],b[13],b[12],b[11],b[10:3],b[2:0]);
    assign bad=boot && a!=b;
endmodule

module witnessed_write(
    input wire clk,reset_n,done,input wire [2:0] command,candidate,
    input wire [4:0] measured_four,output wire bad,success
);
    wire ready,write,locked;
    wire [2:0] data,preview,phase;
    reg [2:0] retained=0;
    tray_shelf check(.*);
    reg released=0,authorized=0;
    reg [2:0] permitted=0;
    reg [4:0] witness=0;
    reg first=0;
    always @(posedge clk)begin
        if(write && done)begin retained<=data;if(data!=0)first<=1;end
        if(!reset_n)begin released<=0;authorized<=0;end
        else begin
            if(command==0)released<=1;
            if(ready && command!=0)begin
                authorized<=released && (command==4 || (command==2 && preview!=0));
                permitted<=command==4?0:preview;witness<=measured_four;
                released<=0;
            end
            if(write && done)authorized<=0;
        end
    end
    assign bad=write && (!authorized || data!=permitted || (data!=0 && witness!=4*data));
    assign success=first && write && done && data!=0 && data!=retained;
endmodule
