// PECAN: Under One Roof. The 10 offer strobes come from an independent
// checker, never host-selected account numbers. Panel commands are independent.
// Each pair of bits means amber then blue. Sources are Cinder AB, Juniper,
// Hazel, Pip and Cinder BA. Only one Cinder is current.
module house_policy(
    input wire [15:0] stored,
    input wire [9:0] offers,
    input wire [1:0] op,       // 0 serve, 1 grant, 2 retire, 3 hand off AB to BA
    input wire [3:0] target,   // exact physical grant or withdrawal address
    input wire paused,
    output reg [15:0] candidate,
    output reg [9:0] winner,
    output wire valid
);
    assign valid=(stored<16'd52488);
    wire rev=stored[2];
    wire [7:0] requests={offers[7:2],rev ? offers[9:8]:offers[1:0]};
    wire target_ok=target<2 ? !rev : (target<8 || (rev && target<10));
    function automatic [12:0] unit(input [2:0] index);
        case(index)
            0:unit=1; 1:unit=3; 2:unit=9; 3:unit=27;
            4:unit=81; 5:unit=243; 6:unit=729; default:unit=2187;
        endcase
    endfunction
    integer i;
    reg [12:0] rem,first_pair;
    reg [7:0] ready,empty;
    reg [1:0] seat;
    reg [2:0] sel;
    reg found;
    always @* begin
        rem=stored[15:3];first_pair=0;ready=0;empty=0;
        for(i=7;i>=0;i=i-1)begin
            if(i==1) first_pair=rem;
            if(rem>=2*unit(i[2:0])) rem=rem-2*unit(i[2:0]);
            else if(rem>=unit(i[2:0]))begin
                ready[i]=1;rem=rem-unit(i[2:0]);
            end else empty[i]=1;
        end
        // Scan in reverse priority order. Later matches overwrite earlier ones.
        sel=0;found=0;seat=0;
        for(i=3;i>=0;i=i-1)begin
            seat=stored[1:0]+i[1:0];
            if(ready[{seat,1'b1}] && requests[{seat,1'b1}])begin
                found=1;sel={seat,1'b1};
            end
            if(ready[{seat,1'b0}] && requests[{seat,1'b0}])begin
                found=1;sel={seat,1'b0};
            end
        end
        candidate=stored;winner=0;
        if(valid && (!paused || op==2))begin
            case(op)
                1: if(target_ok && empty[target[2:0]])
                    candidate=stored+{unit(target[2:0]),3'b0};
                2: if(target_ok && ready[target[2:0]])
                    candidate=stored+{unit(target[2:0]),3'b0};
                3: if(!rev) candidate=stored-{first_pair,3'b0}+16'd4;
                default: if(found)begin
                    candidate=stored+{unit(sel),3'b0};
                    candidate[1:0]=sel[2:1]+2'd1;
                    winner[{rev && sel<2,sel}]=1;
                end
            endcase
        end
    end
endmodule

// ATOMIC=1 single durable word, whole old or whole new after interruption.
// ATOMIC=0 independent low/high bytes of banks A and B plus a selector.
// The adapter must quiesce interrupted writes before reset release.
// done is a durability barrier. The address, data and winner are latched
// before any change in offers can affect another operation.
module house_owner #(parameter ATOMIC=1)(
    input wire clk,reset_n,paused,
    input wire [9:0] offers,
    input wire [1:0] op,
    input wire [3:0] target,
    input wire [15:0] a,b,word_q,
    input wire [7:0] selector,
    input wire done,
    output wire wr, output wire [2:0] addr, output wire [15:0] wdata,
    output wire idle,hold,pause_ack,
    output reg [9:0] start, output wire [1:0] lamps,
    output wire [15:0] current
);
    localparam BOOT=0,IDLE=1,LOW=2,HIGH=3,CHECK=4,SWITCH=5,VERIFY=6,
               FIRE=7,DRAIN=8,FAULT=9;
    reg [3:0] state;
    reg [15:0] old,draft;
    reg [9:0] lane;
    reg dest;
    wire sel=(selector==0);
    assign current=ATOMIC ? word_q : sel ? b : a;
    wire [15:0] staged=dest?b:a;
    wire [7:0] publish=dest?8'h00:8'hff;
    wire [15:0] plan;
    wire [9:0] picked;
    wire valid;
    house_policy arb(current,offers,op,target,paused,plan,picked,valid);
    assign idle=reset_n && state==IDLE && valid;
    assign hold=reset_n && state==FAULT;
    assign pause_ack=idle && paused;
    assign wr=reset_n && (state==LOW || state==HIGH || state==SWITCH);
    assign addr=ATOMIC ? 3'd5 : state==SWITCH ? 3'd4 : {1'b0,dest,state==HIGH};
    assign wdata=ATOMIC ? draft : {8'b0,state==SWITCH ? publish :
                                      state==HIGH ? draft[15:8] : draft[7:0]};
    assign lamps={|(start&10'b1010101010),|(start&10'b0101010101)};

    // A maintained external pause cuts the drive until the gate is idle.
    // It can also be used to retire an individual grant before resuming.
    wire enabled=reset_n && !paused;
    always @(posedge clk or negedge enabled) begin
        if(!enabled)start<=0;
        else if(state==FIRE && current==draft)start<=lane;
        else start<=0;
    end
    always @(posedge clk or negedge reset_n) begin
        if(!reset_n)begin state<=BOOT;old<=0;draft<=0;lane<=0;dest<=0;end
        else case(state)
            BOOT:state<=valid?IDLE:FAULT;
            IDLE:begin
                lane<=0;
                if(!valid)state<=FAULT;
                else if(plan!=current)begin
                    draft<=plan;old<=current;lane<=picked;dest<=!sel;state<=LOW;
                end
            end
            LOW:if(done)state<=ATOMIC?VERIFY:HIGH;
            HIGH:if(done)state<=CHECK;
            CHECK:if(staged==draft && current==old && dest!=sel)state<=SWITCH;
                  else state<=FAULT;
            SWITCH:if(done)state<=VERIFY;
            VERIFY:if(current!=draft || (!ATOMIC && selector!=publish))state<=FAULT;
                   else state<=(lane!=0 && !paused)?FIRE:IDLE;
            FIRE:state<=(current==draft)?DRAIN:FAULT;
            DRAIN:state<=IDLE;
            default:state<=FAULT;
        endcase
    end
endmodule
