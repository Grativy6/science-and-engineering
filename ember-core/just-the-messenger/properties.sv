// Relational property: arbitrary different board histories, identical
// protected inputs. Compare controls as well as every display pulse.
module compare_mail(
    input wire clk,reset_n,stop,local_valid,local_halt,local_fault,
    input wire [8:0] local_piece,
    input wire [1:0] panel,
    input wire [157:0] a,b,
    output wire different,positive
);
    wire [25:0] state_a,state_b;
    wire [154:0] draft_a,draft_b;
    wire pa,pb,notice_a,notice_b;
    wire booted;
    reg boot=0;
    always @(posedge clk)boot<=1;
    assign booted=boot && reset_n;
    messenger left_side(clk,booted,stop,panel,local_valid,local_halt,local_fault,local_piece,
        a[157],a[156],a[155],a[154:0],draft_a,pa,notice_a,
        state_a[0],state_a[1],state_a[2],state_a[3],state_a[4],state_a[5],
        state_a[6],state_a[22:7],state_a[25:23]);
    messenger right_side(clk,booted,stop,panel,local_valid,local_halt,local_fault,local_piece,
        b[157],b[156],b[155],b[154:0],draft_b,pb,notice_b,
        state_b[0],state_b[1],state_b[2],state_b[3],state_b[4],state_b[5],
        state_b[6],state_b[22:7],state_b[25:23]);
    assign different=boot && state_a!=state_b;
    // Require different actual stored drafts during a simultaneous display.
    assign positive=boot && pa && pb && draft_a!=draft_b && state_a[5] && state_b[5];
endmodule

// An independent scoreboard checks the synthetic sequence by its ordinal.
// A valid local sequence and a fresh human turn buy at most one pulse.
module credit_check(
    input wire clk,reset_n,stop,local_valid,local_halt,local_fault,
    input wire [8:0] local_piece,input wire [1:0] panel,input wire [157:0] board,
    output wire bad,repeat_ok
);
    wire ready,execute,credit,ask,spend,display,locked;
    wire [15:0] seat;
    wire [2:0] phase;
    messenger m(clk,reset_n,stop,panel,local_valid,local_halt,local_fault,local_piece,
        board[157],board[156],board[155],board[154:0],,,,
        ready,execute,credit,ask,spend,display,locked,seat,phase);
    reg wrong=0;
    reg [4:0] count=0;
    reg released=0,allow=0,ordered=0,paid=0;
    reg [1:0] total=0;
    wire valid_end=execute && local_halt && !local_valid && !local_fault && !stop &&
                   count==13 && !wrong;
    wire abort_turn=!reset_n || stop || local_fault;
    // The total is an observer, retained across resets.
    always @(posedge clk)begin
        if(display)total<=total+1'b1;
        if(abort_turn)begin
            allow<=0;ordered<=0;paid<=0;released<=0;count<=0;wrong<=0;
        end else begin
            if(panel==0)released<=1;
            if(ready && panel!=0)begin
                allow<=released && panel==2;ordered<=0;paid<=0;released<=0;
            end
            if(!execute)begin count<=0;wrong<=0;end
            else if(local_valid)begin
                if((count<12 && local_piece!=count+9'd1) ||
                   (count==12 && local_piece!=0) || count>12)wrong<=1;
                if(count<14)count<=count+1'b1;
            end
            if(execute && local_halt)begin
                ordered<=valid_end && allow;allow<=0;
            end
            if(spend)begin paid<=ordered;ordered<=0;end
            if(display)paid<=0;
        end
    end
    assign bad=(ask && !valid_end) || (credit && (!allow || !execute)) ||
               (spend && (!ordered || display)) || (display && (!paid || credit)) ||
               (abort_turn && (credit || spend || display)) ||
               (locked && (display || credit || spend));
    assign repeat_ok=total==2;
endmodule
